"""Standalone Qwen v9.1 signal service using only stdlib HTTP + numpy/pandas.

It cannot place orders. It emits closed-daily structural signals to ntfy and,
when credentials are configured, Telegram.
"""
from __future__ import annotations

import argparse
import json
import logging
import msvcrt
import os
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pandas as pd

from qwen_v9_daily_shadow_engine import DailyBreakoutShadowEngine

ROOT=Path(__file__).resolve().parents[1]
RUNTIME=ROOT/"runtime"; RUNTIME.mkdir(parents=True,exist_ok=True)
ENV_FILE=RUNTIME/"qwen_v9_telegram.env"
STATE=RUNTIME/"qwen_v9_signal_state.json"
LOCK=RUNTIME/"qwen_v9_signal_service.lock"
PID=RUNTIME/"qwen_v9_signal_service.pid"
LOG=RUNTIME/"qwen_v9_signal_service.log"
NTFY_URL=os.getenv("V9_ALERT_URL","https://ntfy.sh/trading_alerts")


def load_local_env():
    """Load a small private runtime env file without third-party packages."""
    if not ENV_FILE.exists():return
    for raw in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
        line=raw.strip()
        if not line or line.startswith("#") or "=" not in line:continue
        key,value=line.split("=",1)
        key=key.strip();value=value.strip().strip('"').strip("'")
        if key and key not in os.environ:os.environ[key]=value


load_local_env()

ASSETS={
    "bitcoin":("Bitcoin BTC/USDT","binance","BTCUSDT"),
    "ethereum":("Ethereum ETH/USDT","binance","ETHUSDT"),
    "brent":("Brent Crude Oil","yahoo","BZ=F"),"gold":("Gold","yahoo","GC=F"),
    "silver":("Silver","yahoo","SI=F"),"natural_gas":("Natural Gas","yahoo","NG=F"),
    "copper":("Copper","yahoo","HG=F"),"wheat":("Wheat","yahoo","ZW=F"),
    "corn":("Corn","yahoo","ZC=F"),"soybeans":("Soybeans","yahoo","ZS=F"),
    "coffee":("Coffee","yahoo","KC=F"),"sugar":("Sugar","yahoo","SB=F"),
    "cotton":("Cotton","yahoo","CT=F"),"platinum":("Platinum","yahoo","PL=F"),
    "palladium":("Palladium","yahoo","PA=F"),"usdrub":("USD/RUB","yahoo","USDRUB=X"),
    "cnyrub":("CNY/RUB","yahoo","CNYRUB=X"),"imoex":("MOEX Index","yahoo","IMOEX.ME"),
    "nasdaq100":("NASDAQ 100 Futures","yahoo","NQ=F"),"sp500":("S&P 500 Futures","yahoo","ES=F"),
    "dow":("Dow Futures","yahoo","YM=F"),"russell2000":("Russell 2000 Futures","yahoo","RTY=F"),
    "dax":("DAX","yahoo","^GDAXI"),"ftse100":("FTSE 100","yahoo","^FTSE"),
    "nikkei":("Nikkei 225","yahoo","^N225"),"hangseng":("Hang Seng","yahoo","^HSI"),
    "shanghai":("Shanghai Composite","yahoo","000001.SS"),
}

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s",
                    handlers=[logging.FileHandler(LOG,encoding="utf-8")],force=True)
logger=logging.getLogger("qwen.v9.standalone")


class SingleInstance:
    def __enter__(self):
        self.f=open(LOCK,"a+b")
        if self.f.tell()==0:self.f.write(b"0");self.f.flush()
        self.f.seek(0)
        try:msvcrt.locking(self.f.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:raise RuntimeError("Qwen v9.1 scan already running")
        return self
    def __exit__(self,*_):
        self.f.seek(0)
        try:msvcrt.locking(self.f.fileno(),msvcrt.LK_UNLCK,1)
        finally:self.f.close()


def http_json(url,params=None,method="GET",payload=None,headers=None):
    if params:url=f"{url}?{urlencode(params)}"
    body=json.dumps(payload).encode("utf-8") if payload is not None else None
    h={"User-Agent":"Qwen-V9-Signal/1.0","Accept":"application/json"}
    if headers:h.update(headers)
    if payload is not None:h["Content-Type"]="application/json"
    req=Request(url,data=body,headers=h,method=method)
    with urlopen(req,timeout=20) as response:return json.loads(response.read().decode("utf-8"))


def fetch_binance(symbol):
    rows=http_json("https://api.binance.com/api/v3/klines",{"symbol":symbol,"interval":"1d","limit":300})
    data=[];now=int(time.time()*1000)
    for r in rows:
        if int(r[6])>=now:continue
        data.append((pd.to_datetime(int(r[0]),unit="ms",utc=True),*map(float,(r[1],r[2],r[3],r[4],r[5]))))
    return pd.DataFrame(data,columns=["Date","Open","High","Low","Close","Volume"]).set_index("Date")


def fetch_yahoo(ticker):
    encoded=ticker.replace("^","%5E").replace("=","%3D")
    result=http_json(f"https://query1.finance.yahoo.com/v8/finance/chart/{encoded}",{"range":"2y","interval":"1d","includePrePost":"false"})["chart"]["result"][0]
    timestamps=result.get("timestamp") or []
    if not timestamps:
        return pd.DataFrame(columns=["Open","High","Low","Close","Volume"])
    quote=result["indicators"]["quote"][0]; rows=[]; today=pd.Timestamp.now(tz="UTC").normalize()
    for i,stamp in enumerate(timestamps):
        ts=pd.to_datetime(stamp,unit="s",utc=True)
        vals=[quote.get(k,[None]*len(timestamps))[i] for k in ("open","high","low","close","volume")]
        if ts<today and all(v is not None for v in vals):rows.append((ts,*map(float,vals)))
    return pd.DataFrame(rows,columns=["Date","Open","High","Low","Close","Volume"]).set_index("Date")


def load_state():
    try:return json.loads(STATE.read_text(encoding="utf-8"))
    except Exception:return {"sent":{}}


def save_state(state):
    tmp=STATE.with_suffix(".tmp");tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding="utf-8");tmp.replace(STATE)


def post_ntfy(title,text):
    req=Request(NTFY_URL,data=text.encode("utf-8"),headers={"Title":title,"Priority":"4","Tags":"chart_with_upwards_trend"},method="POST")
    with urlopen(req,timeout=20) as response:return 200<=response.status<300


def telegram_target():
    token=os.getenv("TELEGRAM_BOT_TOKEN") or os.getenv("TG_BOT_TOKEN")
    chat=os.getenv("TELEGRAM_CHAT_ID") or os.getenv("TG_CHAT_ID")
    if not token:return None,None
    if chat:return token,chat
    updates=http_json(f"https://api.telegram.org/bot{token}/getUpdates",{"limit":20,"timeout":0})
    for update in reversed(updates.get("result",[])):
        message=update.get("message") or update.get("channel_post") or update.get("my_chat_member")
        if message and isinstance(message.get("chat"),dict) and message["chat"].get("id") is not None:
            return token,str(message["chat"]["id"])
    return token,None


def post_telegram(title,text):
    token,chat=telegram_target()
    if not token or not chat:return None
    http_json(f"https://api.telegram.org/bot{token}/sendMessage",method="POST",
              payload={"chat_id":chat,"text":f"{title}\n\n{text}","disable_web_page_preview":True})
    return True


def deliver(title,text):
    ok=False
    try:ok=post_ntfy(title,text);logger.info("ntfy delivered: %s",title)
    except Exception as exc:logger.error("ntfy failed: %s",exc)
    try:
        tg=post_telegram(title,text)
        if tg:logger.info("telegram delivered: %s",title)
    except Exception as exc:logger.error("telegram failed: %s",exc)
    return ok


def scan(no_notify=False):
    engine=DailyBreakoutShadowEngine();state=load_state();snapshot=[];signals=[];errors=[]
    for topic,(label,feed,symbol) in ASSETS.items():
        try:
            data=fetch_binance(symbol) if feed=="binance" else fetch_yahoo(symbol)
            row=engine.evaluate(data).to_dict();row.update({"topic":topic,"label":label,"feed":feed,"symbol":symbol})
            snapshot.append(row)
            if row["action"] in {"LONG","SHORT"}:
                key=f"{row['setup_bar_utc']}|{row['action']}"
                if state.setdefault("sent",{}).get(topic)!=key:
                    signals.append(row)
                    patterns=", ".join(row.get("patterns",[])) or "none"
                    text=(f"{label} | {row['action']}\nPattern context: {patterns}\n"
                          f"Reference entry: {row['reference_entry']:.6g}\nStop: {row['stop_loss']:.6g}\n"
                          f"Target: {row['take_profit']:.6g} (2R)\nValidity: {row['validity_daily_bars']} daily bars\n"
                          f"{row['reason']}\nSignal only; no order was placed.")
                    if no_notify or deliver(f"Qwen v9.1 {row['action']} {topic}",text):state["sent"][topic]=key
        except Exception as exc:errors.append({"topic":topic,"error":str(exc)});logger.exception("scan failed: %s",topic)
    tg_token=bool(os.getenv("TELEGRAM_BOT_TOKEN") or os.getenv("TG_BOT_TOKEN"))
    tg_chat=bool(os.getenv("TELEGRAM_CHAT_ID") or os.getenv("TG_CHAT_ID"))
    state.update({"last_scan":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"last_snapshot":snapshot,"last_errors":errors,
                  "telegram_token_present":tg_token,"telegram_chat_explicit":tg_chat,
                  "telegram_configured":tg_token})
    save_state(state);eligible=sum(r["reason"] not in {"insufficient_native_daily_history","insufficient_clean_daily_history"} for r in snapshot)
    logger.info("scan complete: configured=%d fetched=%d eligible=%d signals=%d errors=%d",len(ASSETS),len(snapshot),eligible,len(signals),len(errors))
    return {"configured":len(ASSETS),"fetched":len(snapshot),"eligible":eligible,"signals":signals,"errors":errors}


def main():
    p=argparse.ArgumentParser();p.add_argument("--once",action="store_true");p.add_argument("--no-notify",action="store_true");args=p.parse_args()
    with SingleInstance():
        own=str(os.getpid());PID.write_text(own,encoding="utf-8")
        try:
            result=scan(args.no_notify);print(json.dumps(result,ensure_ascii=False))
        finally:
            try:
                if PID.read_text(encoding="utf-8").strip()==own:PID.unlink()
            except OSError:pass


if __name__=="__main__":main()
