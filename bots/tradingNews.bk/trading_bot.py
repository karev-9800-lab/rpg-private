#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Trading Bot v7.5
Единый файл.

Новое в v7.5:
- Мультитаймфреймовый анализ: 15m, 30m, 4h + базовый 1d
- Логика варианта B: 1d определяет направление, младшие ТФ дают точку входа
- Порог согласия: 75%
- При разногласии: голосование (большинство)

Активы:
- Крипта: BTC, ETH, USDT, USDC
- Товары: Нефть, Золото, Серебро, Газ, Медь, Пшеница, Кукуруза, Соя, Кофе, Сахар, Хлопок, Платина, Палладий
- Индексы: IMOEX, NASDAQ100, S&P500, Dow Jones, Russell 2000, DAX, FTSE100, Nikkei, Hang Seng, Shanghai
- Валюты: USD/RUB, CNY/RUB

Анализ: паттерны + Объём/RSI/Stochastic + МТФ (15m, 30m, 4h, 1d)
Уведомления:
- trading_hourly: сводка всех прогнозов + обычные сигналы
- trading_alerts: срочные сигналы + изменения сигналов
"""

import asyncio
import aiohttp
import hashlib
import logging
import os
import re
import time
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

import pandas as pd
import requests
from aiohttp import ClientSession
from dotenv import load_dotenv

try:
    import feedparser
    from email.utils import parsedate_to_datetime
    FEEDPARSER_AVAILABLE = True
except ImportError:
    FEEDPARSER_AVAILABLE = False

load_dotenv()

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("trading_bot")


# =============================================================================
# ASSETS CONFIG
# =============================================================================

TOPICS = {
    "bitcoin": "Bitcoin BTC/USD",
    "ethereum": "Ethereum ETH/USD",
    "usdt": "Tether USDT",
    "usdc": "USD Coin USDC",
    "нефть": "Brent Crude Oil",
    "золото": "Gold XAU/USD",
    "серебро": "Silver SI/USD",
    "газ": "Natural Gas NG/USD",
    "медь": "Copper HG/USD",
    "пшеница": "Wheat ZW/USD",
    "кукуруза": "Corn ZC/USD",
    "соя": "Soybeans ZS/USD",
    "кофе": "Coffee KC/USD",
    "сахар": "Sugar SB/USD",
    "хлопок": "Cotton CT/USD",
    "платина": "Platinum PL/USD",
    "палладий": "Palladium PA/USD",
    "рубль-доллар": "USD/RUB",
    "yuanrub": "Юань/Рубль фьючерс",
    "имоex": "Индекс МосБиржи",
    "nasdaq100": "NASDAQ 100 Futures",
    "sp500_fut": "S&P 500 E-mini Futures",
    "dow_fut": "Dow Jones E-mini Futures",
    "russell2000": "Russell 2000 Futures",
    "dax": "DAX Index",
    "ftse100": "FTSE 100 Index",
    "nikkei": "Nikkei 225",
    "hangseng": "Hang Seng Index",
    "shanghai": "Shanghai Composite",
}

YAHOO_TICKERS = {
    "нефть": "BZ=F", "золото": "GC=F", "серебро": "SI=F", "газ": "NG=F",
    "медь": "HG=F", "пшеница": "ZW=F", "кукуруза": "ZC=F", "соя": "ZS=F",
    "кофе": "KC=F", "сахар": "SB=F", "хлопок": "CT=F", "платина": "PL=F",
    "палладий": "PA=F", "рубль-доллар": "USDRUB=X", "yuanrub": "CNYRUB=X",
    "imoex": "IMOEX.ME", "nasdaq100": "NQ=F", "sp500_fut": "ES=F",
    "dow_fut": "YM=F", "russell2000": "RTY=F", "dax": "^GDAXI",
    "ftse100": "^FTSE", "nikkei": "^N225", "hangseng": "^HSI", "shanghai": "000001.SS",
}

COINGECKO_IDS = {
    "usdt": "tether", "usdc": "usd-coin",
    "bitcoin": "bitcoin", "ethereum": "ethereum",
}

FALLBACK_TICKERS = {"нефть": "CL=F", "imoex": "IMOEX.ME"}

FALLBACK_PRICES = {
    "нефть": 70.0, "золото": 2350.0, "серебро": 28.0, "газ": 2.5,
    "медь": 4.2, "пшеница": 600.0, "кукуруза": 450.0, "соя": 1200.0,
    "кофе": 220.0, "сахар": 22.0, "хлопок": 80.0, "платина": 950.0, "палладий": 1050.0,
    "рубль-доллар": 92.0, "usdt": 1.0, "usdc": 1.0,
    "bitcoin": 95000.0, "ethereum": 3200.0,
    "imoex": 3000.0, "gldrub": 250000.0, "yuanrub": 11.5,
    "nasdaq100": 18500.0, "sp500_fut": 5200.0, "dow_fut": 39000.0,
    "russell2000": 2000.0, "dax": 18000.0, "ftse100": 8200.0,
    "nikkei": 38000.0, "hangseng": 17000.0, "shanghai": 3100.0,
}

CURRENCY_MAP = {
    "рубль-доллар": "₽", "имоex": "₽", "gldrub": "₽", "yuanrub": "₽",
    "usdt": "$", "usdc": "$", "bitcoin": "$", "ethereum": "$",
    "нефть": "$", "золото": "$", "серебро": "$", "газ": "$",
    "медь": "$", "пшеница": "$", "кукуруза": "$", "соя": "$",
    "кофе": "$", "сахар": "$", "хлопок": "$", "платина": "$", "палладий": "$",
    "nasdaq100": "$", "sp500_fut": "$", "dow_fut": "$", "russell2000": "$",
    "dax": "€", "ftse100": "£", "nikkei": "¥", "hangseng": "HK$", "shanghai": "¥",
}

DEFAULT_CURRENCY = "$"

TRADING_PARAMS = {
    "bitcoin": {"stop_mult": 1.5, "profit_mult": 2.5, "signal_validity": "1-4 часа"},
    "ethereum": {"stop_mult": 1.5, "profit_mult": 2.5, "signal_validity": "1-4 часа"},
    "нефть": {"stop_mult": 1.4, "profit_mult": 2.2, "signal_validity": "2-8 часов"},
    "золото": {"stop_mult": 1.3, "profit_mult": 2.0, "signal_validity": "2-8 часов"},
    "серебро": {"stop_mult": 1.5, "profit_mult": 2.2, "signal_validity": "2-8 часов"},
    "газ": {"stop_mult": 2.0, "profit_mult": 3.0, "signal_validity": "2-8 часов"},
    "медь": {"stop_mult": 1.5, "profit_mult": 2.2, "signal_validity": "2-8 часов"},
    "пшеница": {"stop_mult": 1.5, "profit_mult": 2.2, "signal_validity": "2-8 часов"},
    "кукуруза": {"stop_mult": 1.5, "profit_mult": 2.2, "signal_validity": "2-8 часов"},
    "соя": {"stop_mult": 1.5, "profit_mult": 2.2, "signal_validity": "2-8 часов"},
    "кофе": {"stop_mult": 1.8, "profit_mult": 2.5, "signal_validity": "2-8 часов"},
    "сахар": {"stop_mult": 1.5, "profit_mult": 2.2, "signal_validity": "2-8 часов"},
    "хлопок": {"stop_mult": 1.5, "profit_mult": 2.2, "signal_validity": "2-8 часов"},
    "платина": {"stop_mult": 1.5, "profit_mult": 2.2, "signal_validity": "2-8 часов"},
    "палладий": {"stop_mult": 1.8, "profit_mult": 2.5, "signal_validity": "2-8 часов"},
    "имоex": {"stop_mult": 1.3, "profit_mult": 2.0, "signal_validity": "2-6 часов"},
    "nasdaq100": {"stop_mult": 1.3, "profit_mult": 2.0, "signal_validity": "2-6 часов"},
    "sp500_fut": {"stop_mult": 1.3, "profit_mult": 2.0, "signal_validity": "2-6 часов"},
    "dow_fut": {"stop_mult": 1.3, "profit_mult": 2.0, "signal_validity": "2-6 часов"},
    "russell2000": {"stop_mult": 1.4, "profit_mult": 2.2, "signal_validity": "2-6 часов"},
    "dax": {"stop_mult": 1.3, "profit_mult": 2.0, "signal_validity": "2-6 часов"},
    "ftse100": {"stop_mult": 1.3, "profit_mult": 2.0, "signal_validity": "2-6 часов"},
    "nikkei": {"stop_mult": 1.4, "profit_mult": 2.2, "signal_validity": "2-6 часов"},
    "hangseng": {"stop_mult": 1.4, "profit_mult": 2.2, "signal_validity": "2-6 часов"},
    "shanghai": {"stop_mult": 1.4, "profit_mult": 2.2, "signal_validity": "2-6 часов"},
    "gldrub": {"stop_mult": 1.3, "profit_mult": 2.2, "signal_validity": "2-6 часов"},
    "yuanrub": {"stop_mult": 1.2, "profit_mult": 2.0, "signal_validity": "2-6 часов"},
    "рубль-доллар": {"stop_mult": 1.2, "profit_mult": 1.8, "signal_validity": "2-8 часов"},
    "usdt": {"stop_mult": 0.8, "profit_mult": 1.5, "signal_validity": "2-8 часов"},
    "usdc": {"stop_mult": 0.8, "profit_mult": 1.5, "signal_validity": "2-8 часов"},
}

DEFAULT_TRADING_PARAMS = {"stop_mult": 1.3, "profit_mult": 2.0, "signal_validity": "2-8 часов"}

RSS_FEEDS = {
    "золото": ["https://news.google.com/rss/search?q=gold+price&hl=en-US&gl=US&ceid=US:en"],
    "серебро": ["https://news.google.com/rss/search?q=silver+price&hl=en-US&gl=US&ceid=US:en"],
    "нефть": ["https://news.google.com/rss/search?q=oil+brent+price&hl=en-US&gl=US&ceid=US:en"],
    "газ": ["https://news.google.com/rss/search?q=natural+gas+price&hl=en-US&gl=US&ceid=US:en"],
    "медь": ["https://news.google.com/rss/search?q=copper+price&hl=en-US&gl=US&ceid=US:en"],
    "пшеница": ["https://news.google.com/rss/search?q=wheat+price&hl=en-US&gl=US&ceid=US:en"],
    "кукуруза": ["https://news.google.com/rss/search?q=corn+price&hl=en-US&gl=US&ceid=US:en"],
    "соя": ["https://news.google.com/rss/search?q=soybean+price&hl=en-US&gl=US&ceid=US:en"],
    "кофе": ["https://news.google.com/rss/search?q=coffee+price&hl=en-US&gl=US&ceid=US:en"],
    "сахар": ["https://news.google.com/rss/search?q=sugar+price&hl=en-US&gl=US&ceid=US:en"],
    "хлопок": ["https://news.google.com/rss/search?q=cotton+price&hl=en-US&gl=US&ceid=US:en"],
    "платина": ["https://news.google.com/rss/search?q=platinum+price&hl=en-US&gl=US&ceid=US:en"],
    "палладий": ["https://news.google.com/rss/search?q=palladium+price&hl=en-US&gl=US&ceid=US:en"],
    "bitcoin": ["https://news.google.com/rss/search?q=bitcoin+price&hl=en-US&gl=US&ceid=US:en"],
    "ethereum": ["https://news.google.com/rss/search?q=ethereum+price&hl=en-US&gl=US&ceid=US:en"],
    "рубль-доллар": ["https://news.google.com/rss/search?q=рубль+доллар+курс&hl=ru&gl=RU&ceid=RU:ru"],
    "imoex": ["https://news.google.com/rss/search?q=индекс+мосбиржи&hl=ru&gl=RU&ceid=RU:ru"],
    "nasdaq100": ["https://news.google.com/rss/search?q=nasdaq+100&hl=en-US&gl=US&ceid=US:en"],
    "sp500_fut": ["https://news.google.com/rss/search?q=sp500+futures&hl=en-US&gl=US&ceid=US:en"],
    "dow_fut": ["https://news.google.com/rss/search?q=dow+jones+futures&hl=en-US&gl=US&ceid=US:en"],
    "dax": ["https://news.google.com/rss/search?q=dax+index&hl=en-US&gl=US&ceid=US:en"],
    "ftse100": ["https://news.google.com/rss/search?q=ftse+100&hl=en-US&gl=US&ceid=US:en"],
    "nikkei": ["https://news.google.com/rss/search?q=nikkei+225&hl=en-US&gl=US&ceid=US:en"],
    "hangseng": ["https://news.google.com/rss/search?q=hang+seng+index&hl=en-US&gl=US&ceid=US:en"],
    "shanghai": ["https://news.google.com/rss/search?q=shanghai+composite&hl=en-US&gl=US&ceid=US:en"],
    "gldrub": ["https://news.google.com/rss/search?q=золото+рубль+фьючерс&hl=ru&gl=RU&ceid=RU:ru"],
    "yuanrub": ["https://news.google.com/rss/search?q=юань+рубль+курс&hl=ru&gl=RU&ceid=RU:ru"],
}

KEYWORDS = {
    "золото": {"positive": ["рост","убежище","инфляция","rally","buy"], "negative": ["падение","decline","sell"]},
    "серебро": {"positive": ["рост","rally","buy","demand"], "negative": ["падение","decline","sell"]},
    "нефть": {"positive": ["рост","дефицит","опек","спрос","rally"], "negative": ["падение","избыток","рецессия","decline"]},
    "газ": {"positive": ["рост","дефицит","спрос","холод","rally"], "negative": ["падение","избыток","тёплая зима","decline"]},
    "медь": {"positive": ["рост","спрос","китай","rally"], "negative": ["падение","рецессия","decline"]},
    "пшеница": {"positive": ["рост","дефицит","засуха","урожай","rally"], "negative": ["падение","урожай","избыток","decline"]},
    "кукуруза": {"positive": ["рост","дефицит","засуха","rally"], "negative": ["падение","урожай","избыток","decline"]},
    "соя": {"positive": ["рост","дефицит","спрос","rally"], "negative": ["падение","урожай","избыток","decline"]},
    "кофе": {"positive": ["рост","дефицит","засуха","rally"], "negative": ["падение","урожай","избыток","decline"]},
    "сахар": {"positive": ["рост","дефицит","спрос","rally"], "negative": ["падение","урожай","избыток","decline"]},
    "хлопок": {"positive": ["рост","дефицит","спрос","rally"], "negative": ["падение","урожай","избыток","decline"]},
    "платина": {"positive": ["рост","спрос","авто","rally"], "negative": ["падение","decline","sell"]},
    "палладий": {"positive": ["рост","спрос","авто","дефицит","rally"], "negative": ["падение","decline","sell"]},
    "bitcoin": {"positive": ["рост","ралли","etf","bullish","rally","buy"], "negative": ["падение","crash","dump","bearish","sell-off"]},
    "ethereum": {"positive": ["рост","upgrade","defi","bullish","rally","buy"], "negative": ["падение","hack","bearish","dump"]},
    "рубль-доллар": {"positive": ["укрепление рубля","strengthen"], "negative": ["ослабление рубля","санкции","weakness"]},
    "imoex": {"positive": ["рост","покупки","прибыль","rally"], "negative": ["падение","санкции","распродажа","sell-off"]},
    "nasdaq100": {"positive": ["рост","tech","rally","earnings","buy"], "negative": ["падение","sell-off","correction","bearish"]},
    "sp500_fut": {"positive": ["рост","rally","earnings","buy"], "negative": ["падение","sell-off","correction","bearish"]},
    "dow_fut": {"positive": ["рост","rally","earnings","buy"], "negative": ["падение","sell-off","correction","bearish"]},
    "dax": {"positive": ["рост","rally","earnings","buy"], "negative": ["падение","sell-off","correction","bearish"]},
    "ftse100": {"positive": ["рост","rally","earnings","buy"], "negative": ["падение","sell-off","correction","bearish"]},
    "nikkei": {"positive": ["рост","rally","yen","buy"], "negative": ["падение","sell-off","correction","bearish"]},
    "hangseng": {"positive": ["рост","rally","china","buy"], "negative": ["падение","sell-off","correction","bearish"]},
    "shanghai": {"positive": ["рост","rally","stimulus","buy"], "negative": ["падение","sell-off","correction","bearish"]},
}


# =============================================================================
# PRICE PROVIDER
# =============================================================================

class PriceProvider:
    YAHOO_HEADERS = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json,text/html",
        "Accept-Language": "en-US,en;q=0.9,ru;q=0.8",
    }

    def __init__(self):
        self.cache = {}
        self.last_update = {}

    async def get_history(self, topic, session):
        now = time.time()
        ck = f"history_{topic}"
        ttl = 300 if topic in COINGECKO_IDS else 600
        if ck in self.cache and now - self.last_update.get(ck, 0) < ttl:
            return self.cache[ck]
        data = None
        if topic in COINGECKO_IDS:
            data = await self._fetch_coingecko_history(COINGECKO_IDS[topic], session)
        if data is None or data.empty:
            ticker = YAHOO_TICKERS.get(topic)
            if ticker: data = await self._fetch_yahoo_history(ticker, session)
        if (data is None or data.empty) and topic in FALLBACK_TICKERS:
            data = await self._fetch_yahoo_history(FALLBACK_TICKERS[topic], session)
        if (data is None or data.empty) and topic in ["imoex", "gldrub", "yuanrub"]:
            data = await self._fetch_moex_daily(topic, session)
        if data is not None and not data.empty:
            self.cache[ck] = data; self.last_update[ck] = now; return data
        return None

    async def get_history_timeframe(self, topic, timeframe, session, limit=150):
        now = time.time()
        ck = f"tf_{topic}_{timeframe}"
        if ck in self.cache and now - self.last_update.get(ck, 0) < 45:
            return self.cache[ck]
        data = None
        if topic in COINGECKO_IDS:
            data = await self._fetch_binance_klines(topic, timeframe, session, limit)
        elif topic in ["imoex", "gldrub", "yuanrub"]:
            data = await self._fetch_moex_intraday(topic, timeframe, session, limit)
        else:
            data = await self._fetch_yahoo_timeframe(topic, timeframe, session, limit)
        if data is not None and not data.empty:
            self.cache[ck] = data; self.last_update[ck] = now
        return data

    async def get_current_price(self, topic, session):
        if topic in COINGECKO_IDS:
            p = await self._fetch_coingecko_price(COINGECKO_IDS[topic], session)
            if p: return p
        if topic in ["imoex", "gldrub", "yuanrub"]:
            p = await self._fetch_moex_current_price(topic, session)
            if p: return p
        data = await self.get_history(topic, session)
        if data is not None and not data.empty:
            return float(data["Close"].iloc[-1])
        return FALLBACK_PRICES.get(topic, 100.0)

    def _moex_security(self, topic):
        if topic == "imoex": return "IMOEX"
        if topic == "gldrub": return os.getenv("MOEX_GLDRUB_SECID", "GLDRUB")
        if topic == "yuanrub": return os.getenv("MOEX_YUANRUB_SECID", "UCNYRUB")
        return topic.upper()

    async def _fetch_moex_daily(self, topic, session):
        secid = self._moex_security(topic)
        if topic == "imoex":
            url = f"https://iss.moex.com/iss/engines/stock/markets/index/boards/SNDX/securities/{secid}/candles.json"
        elif topic == "yuanrub":
            url = f"https://iss.moex.com/iss/engines/currency/markets/selt/securities/{secid}/candles.json"
        else:
            url = f"https://iss.moex.com/iss/engines/futures/markets/forts/securities/{secid}/candles.json"
        try:
            df_from = (datetime.now() - timedelta(days=120)).strftime("%Y-%m-%d")
            df_till = datetime.now().strftime("%Y-%m-%d")
            candles = await self._moex_load_candles(session, url, df_from, df_till, 24)
            df = self._moex_candles_to_df(candles)
            if df is not None and not df.empty:
                logger.info(f"✅ MOEX daily {topic}: {len(df)} свечей")
            return df
        except Exception as e:
            logger.warning(f"⚠️ MOEX daily {topic}: {e}"); return None

    async def _fetch_moex_intraday(self, topic, timeframe, session, limit=150):
        secid = self._moex_security(topic)
        if topic == "imoex":
            url = f"https://iss.moex.com/iss/engines/stock/markets/index/boards/SNDX/securities/{secid}/candles.json"
        elif topic == "yuanrub":
            url = f"https://iss.moex.com/iss/engines/currency/markets/selt/securities/{secid}/candles.json"
        else:
            url = f"https://iss.moex.com/iss/engines/futures/markets/forts/securities/{secid}/candles.json"
        try:
            df_from = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
            df_till = datetime.now().strftime("%Y-%m-%d")
            tf_map = {"5m": ("1min","5min"), "15m": ("1min","15min"), "30m": ("1min","30min"),
                      "1m": ("1min",None), "1h": ("60min",None), "4h": ("240min",None), "1d": ("24min",None)}
            if timeframe not in tf_map: return None
            base_interval, resample_rule = tf_map[timeframe]
            if base_interval == "1min": interval_val = 1
            elif base_interval == "60min": interval_val = 60
            elif base_interval == "240min": interval_val = 60  # MOEX не имеет 4h, берём 1h и ресемплим
            elif base_interval == "24min": interval_val = 24
            else: interval_val = 1
            candles = await self._moex_load_candles(session, url, df_from, df_till, interval_val)
            df = self._moex_candles_to_df(candles)
            if df is None or df.empty: return None
            # Ресемплинг для 5m, 15m, 30m, 4h
            if resample_rule:
                df = df.resample(resample_rule).agg({
                    "Open":"first","High":"max","Low":"min","Close":"last","Volume":"sum"
                }).dropna()
            elif timeframe == "4h":
                df = df.resample("4h").agg({
                    "Open":"first","High":"max","Low":"min","Close":"last","Volume":"sum"
                }).dropna()
            df = df.tail(limit)
            return df
        except Exception as e:
            logger.warning(f"⚠️ MOEX intraday {topic} {timeframe}: {e}"); return None

    async def _moex_load_candles(self, session, url, df_from, df_till, interval):
        all_candles, start = [], 0
        while True:
            params = {"from": df_from, "till": df_till, "interval": interval, "start": start}
            async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status != 200: break
                data = await resp.json()
                candles = data.get("candles", {}).get("data", [])
                if not candles: break
                all_candles.extend(candles)
                if len(candles) < 500: break
                start += 500
        return all_candles

    def _moex_candles_to_df(self, candles):
        if not candles or len(candles) < 5: return None
        df = pd.DataFrame(candles, columns=["Open","Close","High","Low","value","Volume","begin","end"])
        df["Date"] = pd.to_datetime(df["begin"])
        df.set_index("Date", inplace=True)
        df = df[["Open","High","Low","Close","Volume"]]
        for col in ["Open","High","Low","Close","Volume"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        return df.dropna().sort_index()

    async def _fetch_moex_current_price(self, topic, session):
        secid = self._moex_security(topic)
        if topic == "imoex":
            url = f"https://iss.moex.com/iss/engines/stock/markets/index/securities/{secid}.json"
        elif topic == "yuanrub":
            url = f"https://iss.moex.com/iss/engines/currency/markets/selt/securities/{secid}.json"
        else:
            url = f"https://iss.moex.com/iss/engines/futures/markets/forts/securities/{secid}.json"
        try:
            async with session.get(url, params={"iss.meta":"off","iss.only":"marketdata"},
                                   timeout=aiohttp.ClientTimeout(total=8)) as resp:
                if resp.status != 200: return None
                data = await resp.json()
                md = data.get("marketdata",{}).get("data",[])
                cols = data.get("marketdata",{}).get("columns",[])
                if not md or not cols: return None
                for cn in ["LAST","CURRENTVALUE","MARKETPRICE","SETTLEPRICE"]:
                    if cn in cols:
                        idx = cols.index(cn)
                        for row in md:
                            if row[idx] is not None and float(row[idx]) > 0:
                                return float(row[idx])
                return None
        except Exception as e:
            logger.debug(f"MOEX current price {topic}: {e}"); return None

    async def _fetch_binance_klines(self, topic, timeframe, session, limit=150):
        symbols = {"bitcoin":"BTCUSDT","ethereum":"ETHUSDT","usdt":"USDTUSDC","usdc":"USDCUSDT"}
        intervals = {"1m":"1m","5m":"5m","15m":"15m","30m":"30m","1h":"1h","4h":"4h","1d":"1d"}
        symbol = symbols.get(topic); interval = intervals.get(timeframe)
        if not symbol or not interval: return None
        try:
            async with session.get("https://api.binance.com/api/v3/klines",
                                   params={"symbol":symbol,"interval":interval,"limit":limit},
                                   timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status != 200: return None
                data = await resp.json()
                if not data or len(data) < 5: return None
                df = pd.DataFrame(data, columns=[
                    "open_time","Open","High","Low","Close","Volume",
                    "close_time","quote_volume","trades","taker_buy_base","taker_buy_quote","ignore"])
                for col in ["Open","High","Low","Close","Volume"]:
                    df[col] = pd.to_numeric(df[col], errors="coerce")
                df["Date"] = pd.to_datetime(df["open_time"], unit="ms")
                df.set_index("Date", inplace=True)
                return df[["Open","High","Low","Close","Volume"]].dropna()
        except Exception as e:
            logger.warning(f"⚠️ Binance error {topic} {timeframe}: {e}"); return None

    async def _fetch_yahoo_history(self, ticker, session):
        return await self._fetch_yahoo_chart(ticker, session, "3mo", "1d", 120)

    async def _fetch_yahoo_timeframe(self, topic, timeframe, session, limit=150):
        ticker = YAHOO_TICKERS.get(topic)
        if not ticker: return None
        config = {"1m":("1d","1m"),"5m":("5d","5m"),"15m":("5d","15m"),
                  "30m":("1mo","30m"),"1h":("1mo","1h"),"4h":("3mo","1h"),"1d":("3mo","1d")}
        if timeframe not in config: return None
        rv, interval = config[timeframe]
        df = await self._fetch_yahoo_chart(ticker, session, rv, interval, limit)
        # Для 4h ресемплим из 1h
        if df is not None and timeframe == "4h":
            df = df.resample("4h").agg({
                "Open":"first","High":"max","Low":"min","Close":"last","Volume":"sum"
            }).dropna()
        return df

    async def _fetch_yahoo_chart(self, ticker, session, range_value, interval, limit=150):
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        try:
            async with session.get(url, params={"range":range_value,"interval":interval,"includePrePost":"false"},
                                   headers=self.YAHOO_HEADERS, timeout=aiohttp.ClientTimeout(total=12)) as resp:
                if resp.status != 200: return None
                data = await resp.json()
                result = data.get("chart",{}).get("result",[])
                if not result: return None
                timestamps = result[0].get("timestamp",[])
                quotes = result[0].get("indicators",{}).get("quote",[{}])[0]
                if not timestamps or not quotes.get("close"): return None
                df = pd.DataFrame({
                    "Date": pd.to_datetime(timestamps, unit="s"),
                    "Open": quotes.get("open",[]), "High": quotes.get("high",[]),
                    "Low": quotes.get("low",[]), "Close": quotes.get("close",[]),
                    "Volume": quotes.get("volume",[]),
                })
                df = df.dropna(subset=["Close"]); df.set_index("Date", inplace=True)
                for col in ["Open","High","Low","Close","Volume"]:
                    df[col] = pd.to_numeric(df[col], errors="coerce")
                df = df.dropna(subset=["Close"])
                if len(df) > limit: df = df.tail(limit)
                return df if len(df) >= 5 else None
        except Exception as e:
            logger.debug(f"Yahoo error {ticker}: {e}"); return None

    async def _fetch_coingecko_history(self, coin_id, session):
        url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
        try:
            async with session.get(url, params={"vs_currency":"usd","days":90,"interval":"daily"},
                                   headers={"User-Agent":"TradingBot/1.0"}, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status != 200: return None
                data = await resp.json()
                prices = data.get("prices",[])
                if len(prices) < 5: return None
                df = pd.DataFrame(prices, columns=["timestamp","Close"])
                df["Date"] = pd.to_datetime(df["timestamp"], unit="ms")
                df.set_index("Date", inplace=True)
                df["Open"] = df["Close"]; df["High"] = df["Close"]*1.01
                df["Low"] = df["Close"]*0.99; df["Volume"] = 0
                return df[["Open","High","Low","Close","Volume"]].dropna()
        except Exception as e:
            logger.debug(f"CoinGecko history {coin_id}: {e}"); return None

    async def _fetch_coingecko_price(self, coin_id, session):
        try:
            async with session.get("https://api.coingecko.com/api/v3/simple/price",
                                   params={"ids":coin_id,"vs_currencies":"usd"},
                                   headers={"User-Agent":"TradingBot/1.0"}, timeout=aiohttp.ClientTimeout(total=5)) as resp:
                if resp.status != 200: return None
                data = await resp.json()
                price = data.get(coin_id,{}).get("usd")
                return float(price) if price else None
        except: return None


# =============================================================================
# TECHNICAL ANALYZER
# =============================================================================

class TechnicalAnalyzer:
    def __init__(self, price_provider): self.provider = price_provider

    async def analyze(self, topic, session):
        data = await self.provider.get_history(topic, session)
        if data is None or data.empty or len(data) < 20:
            return self._fallback_result(FALLBACK_PRICES.get(topic, 100.0))
        return self.analyze_dataframe(data)

    def analyze_dataframe(self, data):
        price = float(data["Close"].iloc[-1])
        rsi = self._rsi(data)
        stoch_k, stoch_d = self._stochastic(data)
        volume_ratio = self._volume_ratio(data)
        return {
            "price": price, "rsi": rsi, "stochastic_k": stoch_k, "stochastic_d": stoch_d,
            "volume_ratio": volume_ratio, "trend": self._trend(data),
            "levels": self._levels(data), "data_available": True, "is_fallback": False,
            "history_days": len(data),
        }

    def _fallback_result(self, price):
        return {
            "price": price, "rsi": 50.0, "stochastic_k": 50.0, "stochastic_d": 50.0,
            "volume_ratio": 1.0, "trend": "unknown",
            "levels": {"support":[price*0.99],"resistance":[price*1.01]},
            "data_available": False, "is_fallback": True,
        }

    def _rsi(self, data, period=14):
        try:
            delta = data["Close"].diff()
            gain = delta.where(delta>0,0).rolling(period).mean()
            loss = (-delta.where(delta<0,0)).rolling(period).mean()
            rs = gain/loss; rsi = 100-(100/(1+rs))
            v = float(rsi.iloc[-1]); return 50.0 if pd.isna(v) else v
        except: return 50.0

    def _stochastic(self, data, k_period=14, d_period=3):
        try:
            low_min = data["Low"].rolling(k_period).min()
            high_max = data["High"].rolling(k_period).max()
            rng = (high_max-low_min).replace(0,1e-10)
            k = 100*(data["Close"]-low_min)/rng; d = k.rolling(d_period).mean()
            kv=float(k.iloc[-1]); dv=float(d.iloc[-1])
            return (50.0 if pd.isna(kv) else kv),(50.0 if pd.isna(dv) else dv)
        except: return 50.0,50.0

    def _volume_ratio(self, data):
        try:
            vol = data["Volume"].fillna(0); avg = vol.rolling(20).mean()
            cur = float(vol.iloc[-1]); av = float(avg.iloc[-1])
            return cur/av if av>0 else 1.0
        except: return 1.0

    def _trend(self, data):
        try:
            p = float(data["Close"].iloc[-1])
            s20 = float(data["Close"].rolling(20).mean().iloc[-1])
            s50 = float(data["Close"].rolling(min(50,len(data))).mean().iloc[-1])
            if p>s20>s50: return "bullish"
            if p<s20<s50: return "bearish"
            if p>s20: return "neutral-bullish"
            if p<s20: return "neutral-bearish"
            return "sideways"
        except: return "unknown"

    def _levels(self, data):
        try:
            r = data.tail(30)
            return {"support":[float(x) for x in sorted(r["Low"].values)[:3]],
                    "resistance":[float(x) for x in sorted(r["High"].values,reverse=True)[:3]]}
        except: return {"support":[],"resistance":[]}


# =============================================================================
# PATTERN ANALYZER
# =============================================================================

class PatternAnalyzer:
    def __init__(self):
        self.enabled = os.getenv("PATTERN_ANALYSIS_ENABLED","true").lower()=="true"

    def analyze_patterns(self, data):
        if not self.enabled or data is None or data.empty or len(data)<30:
            return {"available":False,"patterns":[]}
        patterns = []
        for det in [self._triangle,self._double_bottom,self._double_top,
                    self._head_shoulders,self._bullish_engulfing,self._bearish_engulfing,
                    self._hammer,self._shooting_star,self._doji]:
            p = det(data)
            if p: patterns.append(p)
        return {"available":True,"patterns":patterns,"pattern_count":len(patterns)}

    def _triangle(self, data):
        try:
            r=data.tail(20); h=r["High"].values; l=r["Low"].values
            hr=h.max()-h.min(); lr=l.max()-l.min()
            if hr<lr*0.7: return {"type":"triangle","name":"Треугольник (накопление)","signal":"LONG","strength":0.7,"description":"Сужающийся диапазон, ожидание прорыва вверх"}
            elif lr<hr*0.7: return {"type":"triangle","name":"Треугольник (накопление)","signal":"SHORT","strength":0.7,"description":"Сужающийся диапазон, ожидание прорыва вниз"}
        except: pass
        return None

    def _double_bottom(self, data):
        try:
            r=data.tail(30); l=r["Low"].values; i1=l.argmin(); v1=l[i1]
            rem=l[i1+5:]
            if len(rem)<5: return None
            i2=rem.argmin()+i1+5; v2=l[i2]
            if abs(v1-v2)/v1<0.02: return {"type":"double_bottom","name":"Двойное дно","signal":"LONG","strength":0.8,"description":"Два минимума на одном уровне"}
        except: pass
        return None

    def _double_top(self, data):
        try:
            r=data.tail(30); h=r["High"].values; i1=h.argmax(); v1=h[i1]
            rem=h[i1+5:]
            if len(rem)<5: return None
            i2=rem.argmax()+i1+5; v2=h[i2]
            if abs(v1-v2)/v1<0.02: return {"type":"double_top","name":"Двойная вершина","signal":"SHORT","strength":0.8,"description":"Два максимума на одном уровне"}
        except: pass
        return None

    def _head_shoulders(self, data):
        try:
            r=data.tail(40); h=r["High"].values
            if len(h)<30: return None
            p1,p2,p3=h[:len(h)//3],h[len(h)//3:2*len(h)//3],h[2*len(h)//3:]
            m1,m2,m3=p1.max(),p2.max(),p3.max()
            if m2>m1 and m2>m3 and abs(m1-m3)/m1<0.05:
                return {"type":"head_shoulders","name":"Голова и плечи","signal":"SHORT","strength":0.9,"description":"Три пика, средний выше"}
        except: pass
        return None

    def _bullish_engulfing(self, data):
        try:
            if len(data)<2: return None
            l,p=data.iloc[-1],data.iloc[-2]
            o,c=float(l["Open"]),float(l["Close"]); po,pc=float(p["Open"]),float(p["Close"])
            if c>o and pc<po and c>po and o<pc:
                return {"type":"bullish_engulfing","name":"Бычье поглощение","signal":"LONG","strength":0.7,"description":"Зелёная свеча поглощает красную"}
        except: pass
        return None

    def _bearish_engulfing(self, data):
        try:
            if len(data)<2: return None
            l,p=data.iloc[-1],data.iloc[-2]
            o,c=float(l["Open"]),float(l["Close"]); po,pc=float(p["Open"]),float(p["Close"])
            if c<o and pc>po and c<po and o>pc:
                return {"type":"bearish_engulfing","name":"Медвежье поглощение","signal":"SHORT","strength":0.7,"description":"Красная свеча поглощает зелёную"}
        except: pass
        return None

    def _hammer(self, data):
        try:
            if len(data)<1: return None
            l=data.iloc[-1]; o,c,h,lo=float(l["Open"]),float(l["Close"]),float(l["High"]),float(l["Low"])
            body=abs(c-o)
            if body>0 and (min(o,c)-lo)>body*2 and (h-max(o,c))<body*0.5:
                return {"type":"hammer","name":"Молот","signal":"LONG","strength":0.6,"description":"Длинная нижняя тень"}
        except: pass
        return None

    def _shooting_star(self, data):
        try:
            if len(data)<1: return None
            l=data.iloc[-1]; o,c,h,lo=float(l["Open"]),float(l["Close"]),float(l["High"]),float(l["Low"])
            body=abs(c-o)
            if body>0 and (h-max(o,c))>body*2 and (min(o,c)-lo)<body*0.5:
                return {"type":"shooting_star","name":"Падающая звезда","signal":"SHORT","strength":0.6,"description":"Длинная верхняя тень"}
        except: pass
        return None

    def _doji(self, data):
        try:
            if len(data)<1: return None
            l=data.iloc[-1]; o,c,h,lo=float(l["Open"]),float(l["Close"]),float(l["High"]),float(l["Low"])
            body=abs(c-o); tr=h-lo
            if tr>0 and body<tr*0.1:
                return {"type":"doji","name":"Доджи","signal":"HOLD","strength":0.3,"description":"Неопределённость"}
        except: pass
        return None


# =============================================================================
# MULTI TIMEFRAME ANALYZER (15m, 30m, 4h + базовый 1d)
# =============================================================================

class MultiTimeframeAnalyzer:
    """
    Мультитаймфреймовый анализ.
    
    Логика (Вариант B):
    - 1d определяет направление тренда (LONG/SHORT/HOLD)
    - 15m, 30m, 4h подтверждают направление и дают точку входа
    - Порог согласия: 75% (минимум 3 из 4 ТФ согласны)
    - При разногласии: голосование (большинство побеждает)
    
    Веса: 15m=1, 30m=2, 4h=3, 1d=4 (определяет направление)
    """

    TIMEFRAME_WEIGHTS = {
        "15m": 1,
        "30m": 2,
        "4h": 3,
        "1d": 4,
    }

    HORIZON_MAP = {
        "15m": "15-30 мин",
        "30m": "30 мин - 2 ч",
        "4h": "4-12 часов",
        "1d": "1-7 дней",
    }

    def __init__(self, price_provider, technical):
        self.provider = price_provider
        self.technical = technical
        self.enabled = os.getenv("MULTI_TIMEFRAME_ENABLED", "true").lower() == "true"
        self.timeframes = [
            x.strip() for x in os.getenv("MONITOR_TIMEFRAMES", "15m,30m,4h").split(",")
            if x.strip()
        ]
        self.candles_limit = int(os.getenv("TIMEFRAME_CANDLES_LIMIT", "100"))
        self.min_agreement = int(os.getenv("MIN_TIMEFRAME_AGREEMENT", "75"))

        if self.enabled:
            logger.info(f"📊 МТФ включён: {', '.join(self.timeframes)} + 1d (базовый)")
            logger.info(f"📊 Порог согласия: {self.min_agreement}%")

    async def analyze_multi_timeframe(self, topic: str, session) -> Dict:
        """Анализ по всем таймфреймам с логикой варианта B"""
        if not self.enabled:
            return {"enabled": False}

        results = {}

        # Анализируем базовый дневной ТФ (определяет направление)
        daily_data = await self.provider.get_history(topic, session)
        if daily_data is not None and not daily_data.empty and len(daily_data) >= 20:
            daily_analysis = self._analyze_timeframe(daily_data)
            results["1d"] = daily_analysis
        else:
            results["1d"] = {"available": False, "reason": "нет данных"}

        # Анализируем младшие таймфреймы
        for tf in self.timeframes:
            tf_data = await self.provider.get_history_timeframe(
                topic, tf, session, self.candles_limit
            )
            if tf_data is not None and not tf_data.empty and len(tf_data) >= 20:
                tf_analysis = self._analyze_timeframe(tf_data)
                results[tf] = tf_analysis
            else:
                results[tf] = {"available": False, "reason": "нет данных"}

        return self._apply_variant_b_logic(results)

    def _analyze_timeframe(self, data: pd.DataFrame) -> Dict:
        """Анализ одного таймфрейма"""
        try:
            price = float(data["Close"].iloc[-1])
            rsi = self.technical._rsi(data)
            stoch_k, stoch_d = self.technical._stochastic(data)
            volume_ratio = self.technical._volume_ratio(data)
            trend = self.technical._trend(data)

            ema_signal = self._get_ema_signal(data)
            macd_signal = self._get_macd_signal(data)

            score = 0.0

            if rsi < 30: score += 0.35
            elif rsi > 70: score -= 0.35
            elif rsi < 40: score += 0.12
            elif rsi > 60: score -= 0.12

            if stoch_k < 20: score += 0.18
            elif stoch_k > 80: score -= 0.18

            if volume_ratio > 2.0: score += 0.3
            elif volume_ratio > 1.5: score += 0.2
            elif volume_ratio > 1.0: score += 0.1
            else: score -= 0.1

            if ema_signal == "bullish": score += 0.3
            elif ema_signal == "bearish": score -= 0.3
            elif ema_signal == "bullish_trend": score += 0.15
            elif ema_signal == "bearish_trend": score -= 0.15

            if macd_signal == "bullish": score += 0.3
            elif macd_signal == "bearish": score -= 0.3
            elif macd_signal == "bullish_trend": score += 0.15
            elif macd_signal == "bearish_trend": score -= 0.15

            if "bullish" in trend: score += 0.2
            elif "bearish" in trend: score -= 0.2

            if score >= 0.35:
                signal = "LONG"
            elif score <= -0.35:
                signal = "SHORT"
            else:
                signal = "HOLD"

            return {
                "available": True,
                "price": price,
                "rsi": round(rsi, 1),
                "stochastic_k": round(stoch_k, 1),
                "volume_ratio": round(volume_ratio, 2),
                "ema_signal": ema_signal,
                "macd_signal": macd_signal,
                "trend": trend,
                "signal": signal,
                "score": round(score, 3),
            }

        except Exception as e:
            logger.debug(f"Ошибка анализа ТФ: {e}")
            return {"available": False, "reason": str(e)}

    def _get_ema_signal(self, data: pd.DataFrame) -> str:
        """Упрощённый EMA сигнал"""
        try:
            ema12 = data["Close"].ewm(span=12, adjust=False).mean()
            ema26 = data["Close"].ewm(span=26, adjust=False).mean()
            diff = ema12 - ema26

            for i in range(1, 4):
                if len(diff) > i + 1:
                    if diff.iloc[-i] > 0 and diff.iloc[-i-1] < 0:
                        return "bullish"
                    if diff.iloc[-i] < 0 and diff.iloc[-i-1] > 0:
                        return "bearish"

            if diff.iloc[-1] > 0:
                return "bullish_trend"
            elif diff.iloc[-1] < 0:
                return "bearish_trend"
            return "none"
        except:
            return "none"

    def _get_macd_signal(self, data: pd.DataFrame) -> str:
        """Упрощённый MACD сигнал"""
        try:
            ema12 = data["Close"].ewm(span=12, adjust=False).mean()
            ema26 = data["Close"].ewm(span=26, adjust=False).mean()
            macd_line = ema12 - ema26
            signal_line = macd_line.ewm(span=9, adjust=False).mean()
            histogram = macd_line - signal_line

            for i in range(1, 4):
                if len(histogram) > i + 1:
                    prev = float(histogram.iloc[-i-1])
                    curr = float(histogram.iloc[-i])
                    if prev < 0 and curr > 0:
                        return "bullish"
                    if prev > 0 and curr < 0:
                        return "bearish"

            if macd_line.iloc[-1] > signal_line.iloc[-1]:
                return "bullish_trend"
            elif macd_line.iloc[-1] < signal_line.iloc[-1]:
                return "bearish_trend"
            return "none"
        except:
            return "none"

    def _apply_variant_b_logic(self, results: Dict) -> Dict:
        """
        Логика варианта B:
        - 1d определяет направление
        - Младшие ТФ подтверждают
        - Порог согласия 75%
        - При разногласии: голосование
        """
        daily = results.get("1d", {})

        if not daily.get("available"):
            return {
                "enabled": True,
                "timeframes": results,
                "combined_signal": "HOLD",
                "combined_score": 0,
                "agreement": 0,
                "logic": "нет данных 1d",
            }

        daily_signal = daily.get("signal", "HOLD")
        daily_direction = daily_signal

        confirming = 0
        total_tfs = 0
        weighted_score = 0.0
        total_weight = 0

        for tf, data in results.items():
            if not data.get("available"):
                continue

            total_tfs += 1
            weight = self.TIMEFRAME_WEIGHTS.get(tf, 1)
            total_weight += weight
            weighted_score += data.get("score", 0) * weight

            tf_signal = data.get("signal", "HOLD")
            if tf_signal == daily_direction:
                confirming += 1

        if total_tfs == 0:
            agreement = 0
        else:
            agreement = (confirming / total_tfs) * 100

        if agreement >= self.min_agreement:
            combined_signal = daily_direction
            logic = f"1d={daily_direction}, согласие {agreement:.0f}% ≥ {self.min_agreement}%"
        else:
            if total_weight > 0:
                avg_score = weighted_score / total_weight
                if avg_score >= 0.35:
                    combined_signal = "LONG"
                elif avg_score <= -0.35:
                    combined_signal = "SHORT"
                else:
                    combined_signal = "HOLD"
            else:
                combined_signal = "HOLD"
            logic = f"Разногласие ({agreement:.0f}% < {self.min_agreement}%), голосование"

        combined_score = weighted_score / total_weight if total_weight > 0 else 0

        return {
            "enabled": True,
            "timeframes": results,
            "combined_signal": combined_signal,
            "combined_score": round(combined_score, 3),
            "agreement": round(agreement, 1),
            "daily_direction": daily_direction,
            "logic": logic,
        }

    def format_mtf(self, mtf: Dict) -> str:
        """Форматирование МТФ для уведомления"""
        if not mtf.get("enabled"):
            return ""

        lines = ["📊 МУЛЬТИТАЙМФРЕЙМ:"]

        display_order = ["15m", "30m", "4h", "1d"]

        for tf in display_order:
            data = mtf.get("timeframes", {}).get(tf)
            if not data:
                continue

            if not data.get("available"):
                lines.append(f"   {tf:>4}: ⚠️ нет данных")
                continue

            sig = data.get("signal", "HOLD")
            em = "🟢" if sig == "LONG" else "🔴" if sig == "SHORT" else "⚪"

            rsi = data.get('rsi', 0)
            stoch = data.get('stochastic_k', 0)
            ema = data.get('ema_signal', 'none')
            macd = data.get('macd_signal', 'none')
            score = data.get('score', 0)

            move_pct = abs(score) * 1.5
            direction = "↑" if score > 0.15 else "↓" if score < -0.15 else "→"
            horizon = self.HORIZON_MAP.get(tf, "?")

            if direction == "↑":
                move_str = f"+{move_pct:.2f}%"
            elif direction == "↓":
                move_str = f"-{move_pct:.2f}%"
            else:
                move_str = f"±{move_pct:.2f}%"

            marker = " 👑" if tf == "1d" else ""
            lines.append(
                f"   {tf:>4}{marker}: {em} {sig:<5} "
                f"RSI={rsi:.0f} Stoch={stoch:.0f} "
                f"EMA={ema} MACD={macd} "
                f"score={score:+.2f} → {move_str} ({horizon})"
            )

        combined = mtf.get("combined_signal", "HOLD")
        em = "🟢" if combined == "LONG" else "🔴" if combined == "SHORT" else "⚪"
        score = mtf.get('combined_score', 0)
        agreement = mtf.get('agreement', 0)
        logic = mtf.get('logic', '')

        lines.append(
            f"   ИТОГ: {em} {combined} | score={score:+.2f} | "
            f"согласие {agreement:.0f}% | {logic}"
        )

        return "\n".join(lines)


# =============================================================================
# SIGNAL GENERATOR
# =============================================================================

class SignalGenerator:
    def __init__(self, balance): self.balance = balance

    def generate_signal(self, topic, topic_ru, technical, sentiment, patterns=None, intraday=True):
        price = technical.get("price",0)
        if not price: return None

        rsi=technical.get("rsi",50); stoch=technical.get("stochastic_k",50)
        volume_ratio=technical.get("volume_ratio",1.0); trend=technical.get("trend","unknown")
        levels=technical.get("levels",{"support":[],"resistance":[]})

        score=0.0; details=[]; risks=[]

        if rsi<30: score+=0.35; details.append("RSI перепродан")
        elif rsi>70: score-=0.35; details.append("RSI перекуплен")
        elif rsi<40: score+=0.12
        elif rsi>60: score-=0.12

        if stoch<20: score+=0.18; details.append("Stoch перепродан")
        elif stoch>80: score-=0.18; details.append("Stoch перекуплен")

        if volume_ratio>2.0: score+=0.3; details.append("Объём очень высокий")
        elif volume_ratio>1.5: score+=0.2; details.append("Объём высокий")
        elif volume_ratio>1.0: score+=0.1
        else: score-=0.1

        pattern_name="нет паттерна"
        if patterns and patterns.get("available"):
            pl=patterns.get("patterns",[])
            if pl:
                strongest=max(pl,key=lambda x:x.get("strength",0))
                pattern_name=strongest.get("name","нет паттерна")
                ps=strongest.get("signal"); pstrength=strongest.get("strength",0)
                if ps=="LONG": score+=pstrength*0.5; details.append(f"Паттерн: {pattern_name}")
                elif ps=="SHORT": score-=pstrength*0.5; details.append(f"Паттерн: {pattern_name}")
                else: details.append(f"Паттерн: {pattern_name}")

        ns=0.0
        if sentiment.get("count",0)>0:
            s=sentiment.get("sentiment","neutral")
            if s=="positive": ns+=0.12; details.append("Новости позитивные")
            elif s=="negative": ns-=0.12; details.append("Новости негативные")
        score+=ns

        if score>=0.35: action,action_ru="LONG","ПОКУПКА / LONG"
        elif score<=-0.35: action,action_ru="SHORT","ПРОДАЖА / SHORT"
        else: action,action_ru="HOLD","ОЖИДАНИЕ"

        confidence=int(min(95,max(30,50+abs(score)*45)))
        if patterns and patterns.get("available") and patterns.get("patterns"):
            strongest=max(patterns.get("patterns",[]),key=lambda x:x.get("strength",0))
            confidence+=int(strongest.get("strength",0)*10); confidence=min(95,confidence)
        if technical.get("is_fallback"): confidence=max(25,confidence-25); risks.append("Нет истории")

        params=TRADING_PARAMS.get(topic,DEFAULT_TRADING_PARAMS)
        sm=params["stop_mult"]; pm=params["profit_mult"]; sv=params["signal_validity"]
        atr=price*0.01

        if action=="LONG":
            entry=price; sl=price-atr*sm; tp1=price+atr*pm*0.5; tp2=price+atr*pm*0.8; tp3=price+atr*pm; cancel=sl
        elif action=="SHORT":
            entry=price; sl=price+atr*sm; tp1=price-atr*pm*0.5; tp2=price-atr*pm*0.8; tp3=price-atr*pm; cancel=sl
        else:
            entry=price; sl=price-atr*sm; tp1=price+atr*pm*0.5; tp2=price+atr*pm*0.8; tp3=price+atr*pm; cancel=price

        rpu=abs(entry-sl); mr=self.balance*float(os.getenv("MAX_RISK_PER_TRADE","0.01"))
        su=mr/rpu if rpu>0 else 0; psp=min(25,su*price/self.balance*100) if rpu>0 else 0

        if action=="LONG": em=(tp3-price)/price*100; d="рост"; cc=f"Отмена ниже {sl:.6f}"
        elif action=="SHORT": em=(price-tp3)/price*100; d="падение"; cc=f"Отмена выше {sl:.6f}"
        else: em=0; d="боковик"; cc="Нет сигнала"

        if confidence>=75: rl={"level":"НИЗКИЙ","emoji":"🟢"}
        elif confidence>=60: rl={"level":"СРЕДНИЙ","emoji":"🟡"}
        else: rl={"level":"ВЫСОКИЙ","emoji":"🔴"}

        if sentiment.get("count",0)<2: risks.append("Мало новостей")

        reasoning=[f"score={score:+.2f}",f"RSI={rsi:.0f}",f"Stoch={stoch:.0f}",f"Vol={volume_ratio:.2f}",f"Pat={pattern_name}"]

        return {
            "topic":topic,"topic_ru":topic_ru,"action":action,"action_ru":action_ru,
            "confidence":confidence,"sentiment":sentiment.get("sentiment","neutral"),
            "sentiment_score":sentiment.get("score",0.5),"news_count":sentiment.get("count",0),
            "reasoning":", ".join(reasoning),"reasoning_details":details[:6],
            "risk_factors":risks[:6],"cancel_condition":cc,"signal_validity":sv,
            "summary":f"{d}, RSI={rsi:.0f}, Pat={pattern_name}",
            "price":price,
            "prediction":{"direction_ru":d,"expected_move_pct":round(abs(em),2),"target_realistic":round(tp3,6),"horizon":sv},
            "risk_level":rl,"stop_loss":round(sl,6),"take_profit":round(tp3,6),
            "entry_ideal":round(entry,6),
            "take_profit_1":round(tp1,6),"take_profit_2":round(tp2,6),"take_profit_3":round(tp3,6),
            "tp1_partial":0.5,"tp2_partial":0.3,"tp3_partial":0.2,
            "cancel_level":round(cancel,6),
            "support_levels":levels.get("support",[]),"resistance_levels":levels.get("resistance",[]),
            "entry_price":round(entry,6),"position_size_pct":round(psp,2),
            "technical":technical,"patterns":patterns or {},"news_items":[],
        }


# =============================================================================
# NEWS AGGREGATOR
# =============================================================================

class NewsAggregator:
    async def fetch_news(self, topic):
        if not FEEDPARSER_AVAILABLE: return []
        feeds=RSS_FEEDS.get(topic,[]); news=[]
        for url in feeds:
            try:
                feed=feedparser.parse(url)
                for entry in feed.entries[:8]:
                    title=entry.get("title","").strip()
                    if not title: continue
                    published=datetime.now()
                    if entry.get("published"):
                        try:
                            parsed=parsedate_to_datetime(entry["published"])
                            published=parsed.replace(tzinfo=None) if parsed.tzinfo else parsed
                        except: pass
                    summary=re.sub("<[^<]+?>","",entry.get("summary",entry.get("description","")))
                    news.append({"topic":topic,"title":title,"url":entry.get("link",""),
                                 "published":published,"source":feed.feed.get("title","")[:100],"content":summary[:500]})
            except Exception as e: logger.debug(f"RSS error {topic}: {e}")
        seen,unique=set(),[]
        for item in news:
            key=item["title"][:60].lower()
            if key not in seen: seen.add(key); unique.append(item)
        cutoff=datetime.now()-timedelta(hours=24)
        recent=[x for x in unique if x["published"]>cutoff]
        return recent if recent else unique[:10]

    def analyze_sentiment(self, topic, news):
        if not news: return {"sentiment":"neutral","score":0.5,"count":0,"key_factors":[]}
        kws=KEYWORDS.get(topic,{"positive":[],"negative":[]})
        pc,nc,factors=0,0,[]
        for item in news:
            text=f"{item['title']} {item.get('content','')}".lower()
            pos=[w for w in kws["positive"] if w.lower() in text]
            neg=[w for w in kws["negative"] if w.lower() in text]
            if pos: pc+=len(pos); factors.append(f"📈 {item['title'][:70]}")
            if neg: nc+=len(neg); factors.append(f"📉 {item['title'][:70]}")
        if pc==0 and nc==0: s,sc="neutral",0.5
        elif pc>nc*1.3: s,sc="positive",min(0.9,0.5+pc/max(pc+nc,1)*0.35)
        elif nc>pc*1.3: s,sc="negative",max(0.1,0.5-nc/max(pc+nc,1)*0.35)
        else: s,sc="neutral",0.5
        return {"sentiment":s,"score":sc,"count":len(news),"key_factors":list(dict.fromkeys(factors))[:5]}


# =============================================================================
# ACTIVE MONITOR
# =============================================================================

class ActiveMonitor:
    MONITOR_FILE = os.getenv("MONITOR_FILE","monitor_list.txt")

    def __init__(self):
        self.monitors={}; self.last_file_mtime=0
        self.notify_mode=os.getenv("NOTIFY_MODE","smart")
        self.notify_interval=int(os.getenv("NOTIFY_INTERVAL_MINUTES","60"))*60
        self._ensure_file(); self.load_monitor_list()

    def _ensure_file(self):
        if os.path.exists(self.MONITOR_FILE): return
        content="""# Файл мониторинга активов
# Формат: актив|интервал_минут|причина
#
# Доступные: нефть, золото, серебро, газ, медь, пшеница, кукуруза, соя, кофе, сахар, хлопок, платина, палладий
# bitcoin, ethereum, usdt, usdc, рубль-доллар, yuanrub
# imoex, nasdaq100, sp500_fut, dow_fut, russell2000, dax, ftse100, nikkei, hangseng, shanghai
#
# Примеры:
# bitcoin|60|BTC
# золото|60|Gold
# nasdaq100|60|NQ
# нефть|60|Brent
"""
        with open(self.MONITOR_FILE,"w",encoding="utf-8") as f: f.write(content)
        logger.info(f"📄 Создан {self.MONITOR_FILE}")

    def load_monitor_list(self):
        try:
            if not os.path.exists(self.MONITOR_FILE): return False
            mtime=os.path.getmtime(self.MONITOR_FILE)
            if mtime==self.last_file_mtime: return False
            new={}
            with open(self.MONITOR_FILE,"r",encoding="utf-8") as f:
                for ln,line in enumerate(f,1):
                    line=line.strip()
                    if not line or line.startswith("#"): continue
                    parts=line.split("|"); asset=parts[0].strip().lower()
                    if asset not in TOPICS:
                        logger.warning(f"⚠️ monitor_list строка {ln}: неизвестный актив {asset}"); continue
                    interval=60
                    if len(parts)>1:
                        try: interval=max(1,min(int(parts[1].strip()),1440))
                        except: interval=60
                    reason=parts[2].strip() if len(parts)>2 else ""
                    old=self.monitors.get(asset,{})
                    new[asset]={"interval":interval*60,"interval_minutes":interval,"reason":reason,
                                "last_check":old.get("last_check",0),"last_signal":old.get("last_signal"),
                                "last_confidence":old.get("last_confidence",0),
                                "last_notification_time":old.get("last_notification_time",0),
                                "first_check_done":old.get("first_check_done",False),
                                "signals_sent":old.get("signals_sent",0)}
            self.monitors=new; self.last_file_mtime=mtime
            if self.monitors: logger.info(f"📄 Мониторинг: {', '.join(self.monitors.keys())}")
            return True
        except Exception as e: logger.error(f"❌ Ошибка monitor_list: {e}"); return False

    def has_any_monitors(self): return bool(self.monitors)

    def get_due_topics(self):
        now=time.time()
        return [t for t,d in self.monitors.items() if now-d.get("last_check",0)>=d["interval"]]

    def mark_checked(self, topic):
        if topic in self.monitors: self.monitors[topic]["last_check"]=time.time()

    def should_notify(self, topic, action, confidence):
        data=self.monitors.get(topic,{}); la=data.get("last_signal"); lc=data.get("last_confidence",0)
        if self.notify_mode=="always": return True,"always"
        if self.notify_mode=="changes":
            if la is None: return True,"first_signal"
            if la!=action: return True,"signal_changed"
            if abs(confidence-lc)>=15: return True,"confidence_changed"
            return False,"no_change"
        if not data.get("first_check_done",False): return True,"first_check"
        if la!=action: return True,"signal_changed"
        if abs(confidence-lc)>=15: return True,"confidence_changed"
        ln=data.get("last_notification_time",0)
        if time.time()-ln>=self.notify_interval: return True,"periodic_update"
        return False,"no_change"

    def update_signal(self, topic, action, confidence):
        if topic in self.monitors:
            self.monitors[topic]["last_signal"]=action; self.monitors[topic]["last_confidence"]=confidence

    def mark_notified(self, topic):
        if topic in self.monitors:
            self.monitors[topic]["last_notification_time"]=time.time()
            self.monitors[topic]["first_check_done"]=True; self.monitors[topic]["signals_sent"]+=1


# =============================================================================
# NOTIFIER
# =============================================================================

class NtfyNotifier:
    def __init__(self):
        self.main_url=os.getenv("NTFY_URL_MAIN","https://ntfy.sh/trading_hourly")
        self.alerts_url=os.getenv("NTFY_URL_ALERTS","https://ntfy.sh/trading_alerts")
        self.main_enabled=os.getenv("NTFY_ENABLED_MAIN","true").lower()=="true"
        self.alerts_enabled=os.getenv("NTFY_ENABLED_ALERTS","true").lower()=="true"
        self.sent_hashes=set(); self.sent_alert_hashes=set()
        if self.main_enabled: logger.info(f"📢 Канал сводок: {self.main_url}")
        if self.alerts_enabled: logger.info(f"🚨 Канал корректировок: {self.alerts_url}")

    def send_to_main(self, title, message, priority=3, tags=None):
        return self._send(self.main_url, self.main_enabled, title, message, priority, tags)

    def send_to_alerts(self, title, message, priority=4, tags=None):
        return self._send(self.alerts_url, self.alerts_enabled, title, message, priority, tags)

    def _send(self, url, enabled, title, message, priority, tags):
        if not enabled: return False
        ct=re.sub(r"[^\x00-\x7F]+","",title).strip() or "Signal"
        headers={"Title":ct,"Priority":str(priority)}
        if tags: headers["Tags"]=",".join(re.sub(r"[^\x00-\x7F]+","",t) for t in tags)
        try:
            resp=requests.post(url,data=message.encode("utf-8"),headers=headers,timeout=10)
            if resp.status_code in [200,201,202]: logger.info(f"📢 Отправлено: {title[:60]}"); return True
            logger.warning(f"⚠️ NTFY HTTP {resp.status_code}"); return False
        except Exception as e: logger.error(f"❌ NTFY error: {e}"); return False

    def _signal_hash(self, topic, signal):
        key=f"{topic}|{signal.get('action')}|{signal.get('confidence')}|{round(signal.get('price',0),4)}|{signal.get('prediction',{}).get('horizon')}"
        return hashlib.md5(key.encode()).hexdigest()

    def _fmt_price(self, topic, price):
        c=CURRENCY_MAP.get(topic,DEFAULT_CURRENCY)
        if price>=1000: return f"{c}{price:,.2f}"
        if price>=1: return f"{c}{price:.4f}"
        return f"{c}{price:.6f}"

    def send_summary_notification_to_main(self, signals, balance):
        """Сводное уведомление → ОСНОВНОЙ канал"""
        mc=int(os.getenv("MIN_SIGNAL_CONFIDENCE","70"))
        longs=[(t,s) for t,s in signals.items() if s.get("action")=="LONG" and s.get("confidence",0)>=mc]
        shorts=[(t,s) for t,s in signals.items() if s.get("action")=="SHORT" and s.get("confidence",0)>=mc]
        holds=[(t,s) for t,s in signals.items() if s.get("action")=="HOLD"]
        longs=sorted(longs,key=lambda x:x[1].get("confidence",0),reverse=True)[:3]
        shorts=sorted(shorts,key=lambda x:x[1].get("confidence",0),reverse=True)[:3]
        holds=sorted(holds,key=lambda x:x[1].get("confidence",0),reverse=True)
        if not longs and not shorts and not holds: return

        title = f"Summary {datetime.now().strftime('%H:%M')} - {len(longs)}L {len(shorts)}S {len(holds)}H"

        msg=f"📊 ПРОГНОЗЫ НА СЕГОДНЯ\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        if longs:
            msg+=f"🟢 ЛОНГ ({len(longs)}):\n\n"
            for i,(t,s) in enumerate(longs,1): msg+=self._fmt_sig(t,s,i,"ЛОНГ")+"\n"
        if shorts:
            msg+=f"🔴 ШОРТ ({len(shorts)}):\n\n"
            for i,(t,s) in enumerate(shorts,1): msg+=self._fmt_sig(t,s,i,"ШОРТ")+"\n"
        if holds:
            msg+=f"⚪ HOLD ({len(holds)}):\n\n"
            for i,(t,s) in enumerate(holds,1): msg+=self._fmt_hold(t,s,i)+"\n"
        msg+=f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n⏰ {datetime.now().strftime('%H:%M')} | Баланс: ${balance:,.2f}\n"
        self.send_to_main(title,msg,4,["chart","bar_chart"])

    def _fmt_sig(self, topic, signal, index, stype):
        msg=f"{index}. {TOPICS.get(topic,topic)}: {signal['confidence']}% ({stype})\n"
        msg+=f"   💰 {self._fmt_price(topic,signal['price'])} | ⏱️ {signal.get('prediction',{}).get('horizon','?')}\n"
        msg+=f"   🎯 Вход: {self._fmt_price(topic,signal['entry_ideal'])} | Стоп: {self._fmt_price(topic,signal['stop_loss'])} | Тейк: {self._fmt_price(topic,signal['take_profit_3'])}\n"
        details=signal.get("reasoning_details",[])
        if details: msg+="   На основе: "+" | ".join(details[:3])+"\n"
        tech=signal.get("technical",{})
        msg+=f"   📊 RSI={tech.get('rsi',0):.0f} Stoch={tech.get('stochastic_k',0):.0f} Vol={tech.get('volume_ratio',1):.2f}\n"
        # НОВОЕ: МТФ в сводке
        mtf=signal.get("multi_timeframe",{})
        if mtf.get("enabled"):
            mtf_fmt = MultiTimeframeAnalyzer.__new__(MultiTimeframeAnalyzer)
            msg += f"\n{mtf_fmt.format_mtf(mtf)}\n"
        patterns=signal.get("patterns",{})
        if patterns.get("available") and patterns.get("patterns"):
            for p in patterns.get("patterns",[])[:2]:
                msg+=f"   📐 {p.get('name','?')} — {p.get('description','')}\n"
        nc=signal.get("news_count",0)
        if nc>0: msg+=f"   📰 Новости: {nc} шт ({signal.get('sentiment','neutral')})\n"
        return msg

    def _fmt_hold(self, topic, signal, index):
        msg=f"{index}. {TOPICS.get(topic,topic)}: {signal['confidence']}% (ожидание)\n"
        msg+=f"   💰 {self._fmt_price(topic,signal['price'])} | ⏱️ {signal.get('prediction',{}).get('horizon','?')}\n"
        details=signal.get("reasoning_details",[])
        if details: msg+="   На основе: "+" | ".join(details[:2])+"\n"
        else: msg+="   Нет явного сигнала\n"
        tech=signal.get("technical",{})
        msg+=f"   📊 RSI={tech.get('rsi',0):.0f} Stoch={tech.get('stochastic_k',0):.0f} Vol={tech.get('volume_ratio',1):.2f}\n"
        # НОВОЕ: МТФ в сводке
        mtf=signal.get("multi_timeframe",{})
        if mtf.get("enabled"):
            mtf_fmt = MultiTimeframeAnalyzer.__new__(MultiTimeframeAnalyzer)
            msg += f"\n{mtf_fmt.format_mtf(mtf)}\n"
        patterns=signal.get("patterns",{})
        if patterns.get("available") and patterns.get("patterns"):
            for p in patterns.get("patterns",[])[:2]:
                msg+=f"   📐 {p.get('name','?')} — {p.get('description','')}\n"
        nc=signal.get("news_count",0)
        if nc>0: msg+=f"   📰 Новости: {nc} шт ({signal.get('sentiment','neutral')})\n"
        return msg

    def send_urgent_signal_notification(self, topic, signal):
        h=self._signal_hash(topic,signal)
        if h in self.sent_alert_hashes: return
        self.sent_alert_hashes.add(h)
        msg=self._fmt_compact(signal)
        title=f"{topic.upper()} {signal['action']} {signal['confidence']}%"
        self.send_to_alerts(title,msg,5,["rotating_light","chart"])

    def send_signal_change_notification(self, topic, signal, change_type):
        h=self._signal_hash(topic,signal)
        if h in self.sent_alert_hashes: return
        self.sent_alert_hashes.add(h)
        msg=f"📊 КОРРЕКТИРОВКА: {change_type}\n\n"+self._fmt_compact(signal)
        title=f"{topic.upper()} {signal['action']} {signal['confidence']}%"
        self.send_to_alerts(title,msg,4,["arrows_counterclockwise","chart"])

    def send_regular_signal_notification(self, topic, signal):
        mc=int(os.getenv("MIN_SIGNAL_CONFIDENCE","70"))
        if signal["confidence"]<mc: return
        h=self._signal_hash(topic,signal)
        if h in self.sent_hashes: return
        self.sent_hashes.add(h)
        title=f"{topic.upper()} {signal['action']} {signal['confidence']}%"
        self.send_to_main(title,self._fmt_compact(signal),3,["chart","robot"])

    def _fmt_compact(self, signal):
        topic=signal["topic"]; price=signal["price"]; pred=signal.get("prediction",{})
        msg=f"{signal['action_ru']} | {TOPICS.get(topic,topic)}\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        msg+=f"💰 {self._fmt_price(topic,price)} | 📊 {signal['confidence']}% | ⏱️ {pred.get('horizon','?')}\n"
        msg+=f"📈 Прогноз: {pred.get('expected_move_pct',0):.2f}%\n\n"
        msg+=f"📍 Вход: {self._fmt_price(topic,signal['entry_ideal'])} | 🛑 Стоп: {self._fmt_price(topic,signal['stop_loss'])}\n"
        msg+=f"🎯 TP1: {self._fmt_price(topic,signal['take_profit_1'])} | TP3: {self._fmt_price(topic,signal['take_profit_3'])}\n\n"
        tech=signal.get("technical",{})
        msg+=f"RSI: {tech.get('rsi',0):.0f} | Stoch: {tech.get('stochastic_k',0):.0f} | Vol: {tech.get('volume_ratio',1):.2f}\n"
        # НОВОЕ: МТФ в компактном формате
        mtf=signal.get("multi_timeframe",{})
        if mtf.get("enabled"):
            mtf_fmt = MultiTimeframeAnalyzer.__new__(MultiTimeframeAnalyzer)
            msg += f"\n{mtf_fmt.format_mtf(mtf)}\n"
        patterns=signal.get("patterns",{})
        if patterns.get("available") and patterns.get("patterns"):
            msg+="\n📐 Паттерны:\n"
            for p in patterns.get("patterns",[])[:2]:
                msg+=f"   • {p.get('name','?')} — {p.get('description','')}\n"
        details=signal.get("reasoning_details",[])
        if details: msg+=f"\n💡 {details[0]}\n"
        msg+=f"\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n⏰ {datetime.now().strftime('%H:%M')}\n"
        return msg


# =============================================================================
# NOTIFICATION MANAGER
# =============================================================================

class NotificationManager:
    def __init__(self):
        self.last_signals={}; self.urgent_confidence=int(os.getenv("URGENT_SIGNAL_CONFIDENCE","80"))

    def should_send_urgent_signal(self, topic, signal):
        if signal["action"]=="HOLD": return False
        if signal["confidence"]<self.urgent_confidence: return False
        last=self.last_signals.get(topic)
        if not last: return True
        if last["action"]!=signal["action"]: return True
        if signal["confidence"]-last["confidence"]>=15: return True
        return False

    def is_signal_changed(self, topic, signal):
        last=self.last_signals.get(topic)
        if not last: return signal["action"]!="HOLD"
        if last["action"]!=signal["action"]: return True
        if abs(signal["confidence"]-last["confidence"])>=15: return True
        return False

    def update(self, topic, signal):
        self.last_signals[topic]={"action":signal["action"],"confidence":signal["confidence"],
                                   "price":signal.get("price",0),"timestamp":datetime.now()}


# =============================================================================
# BOT
# =============================================================================

class TradingBot:
    def __init__(self, initial_balance=10000):
        self.balance=initial_balance; self.signals={}; self.technical_cache={}
        self.price_provider=PriceProvider()
        self.technical=TechnicalAnalyzer(self.price_provider)
        self.pattern_analyzer=PatternAnalyzer()
        # НОВОЕ: Мультитаймфреймовый анализатор
        self.mtf=MultiTimeframeAnalyzer(self.price_provider, self.technical)
        self.news=NewsAggregator()
        self.signal_gen=SignalGenerator(initial_balance)
        self.notifier=NtfyNotifier()
        self.active_monitor=ActiveMonitor()
        self.notification_mgr=NotificationManager()
        logger.info("🚀 Trading Bot v7.5 запущен")
        logger.info(f"💰 Баланс: ${self.balance:.2f} | Активов: {len(TOPICS)}")

    async def process_topic(self, topic, session, include_patterns=True):
        try:
            topic_ru=TOPICS.get(topic,topic)
            technical=await self.technical.analyze(topic,session)
            self.technical_cache[topic]=technical
            patterns=None
            if include_patterns and self.pattern_analyzer.enabled:
                data=await self.price_provider.get_history(topic,session)
                if data is not None and not data.empty:
                    patterns=self.pattern_analyzer.analyze_patterns(data)

            # НОВОЕ: Мультитаймфреймовый анализ
            mtf_data=None
            if self.mtf.enabled:
                mtf_data=await self.mtf.analyze_multi_timeframe(topic,session)

            news_list=await self.news.fetch_news(topic)
            sentiment=self.news.analyze_sentiment(topic,news_list)
            signal=self.signal_gen.generate_signal(topic,topic_ru,technical,sentiment,patterns,True)
            if not signal: return None

            # НОВОЕ: Добавляем МТФ данные в сигнал
            signal["multi_timeframe"]=mtf_data or {}

            # НОВОЕ: Корректируем сигнал на основе МТФ
            if mtf_data and mtf_data.get("enabled"):
                mtf_signal=mtf_data.get("combined_signal","HOLD")
                mtf_agreement=mtf_data.get("agreement",0)
                # Если МТФ даёт чёткий сигнал с высоким согласием — корректируем
                if mtf_agreement>=75 and mtf_signal!="HOLD":
                    if signal["action"]!=mtf_signal:
                        logger.info(f"🔄 {topic}: МТФ корректирует {signal['action']} → {mtf_signal} (согласие {mtf_agreement:.0f}%)")
                        signal["action"]=mtf_signal
                        signal["action_ru"]="ПОКУПКА / LONG" if mtf_signal=="LONG" else "ПРОДАЖА / SHORT"
                        signal["confidence"]=min(95,signal["confidence"]+10)

            pn="нет"
            if patterns and patterns.get("available") and patterns.get("patterns"):
                strongest=max(patterns.get("patterns",[]),key=lambda x:x.get("strength",0))
                pn=strongest.get("name","нет")

            mtf_sig = mtf_data.get('combined_signal', 'off') if mtf_data else 'off'
            logger.info(f"📊 {topic}: {signal['action']} conf={signal['confidence']}% RSI={signal['technical']['rsi']:.0f} Pat={pn} МТФ={mtf_sig}")
            return signal
        except Exception as e: logger.error(f"❌ process_topic {topic}: {e}",exc_info=True); return None

    async def run_cycle(self):
        logger.info("="*70)
        logger.info(f"🔄 Основной цикл {datetime.now().strftime('%H:%M:%S')}")
        self.active_monitor.load_monitor_list()
        cycle_signals={}; urgent=[]; changed=[]
        async with ClientSession() as session:
            tasks=[self.process_topic(t,session,True) for t in TOPICS.keys()]
            results=await asyncio.gather(*tasks,return_exceptions=True)
        for topic,result in zip(TOPICS.keys(),results):
            if isinstance(result,Exception): logger.error(f"❌ {topic}: {result}"); continue
            if not result: continue
            cycle_signals[topic]=result; self.signals[topic]=result
            iu=self.notification_mgr.should_send_urgent_signal(topic,result)
            ic=self.notification_mgr.is_signal_changed(topic,result)
            if iu: urgent.append((topic,result))
            elif ic: changed.append((topic,result))
            self.notification_mgr.update(topic,result)
        # Сводка в ОСНОВНОЙ канал
        self.notifier.send_summary_notification_to_main(cycle_signals,self.balance)
        for topic,signal in cycle_signals.items():
            ii=(signal["action"]!="HOLD" and signal["confidence"]>=int(os.getenv("MIN_SIGNAL_CONFIDENCE","70")))
            if ii: self.notifier.send_regular_signal_notification(topic,signal)
        ut=set()
        for topic,signal in urgent:
            self.notifier.send_urgent_signal_notification(topic,signal); ut.add(topic)
        for topic,signal in changed:
            if topic in ut: continue
            if signal["confidence"]>=60:
                self.notifier.send_signal_change_notification(topic,signal,"Изменение сигнала")
        logger.info(f"✅ Цикл завершён: {len(cycle_signals)} сигналов, {len(urgent)} срочных, {len(changed)} изменений")
        return cycle_signals

    async def fast_monitor_loop(self):
        logger.info("⚡ Быстрый мониторинг запущен")
        while True:
            try:
                await asyncio.sleep(60)
                self.active_monitor.load_monitor_list()
                due=self.active_monitor.get_due_topics()
                if not due: continue
                logger.info(f"⚡ Проверка: {', '.join(due)}")
                async with ClientSession() as session:
                    tasks=[self.process_topic(t,session,True) for t in due]
                    results=await asyncio.gather(*tasks,return_exceptions=True)
                for topic,result in zip(due,results):
                    self.active_monitor.mark_checked(topic)
                    if isinstance(result,Exception): logger.error(f"❌ {topic}: {result}"); continue
                    if not result: continue
                    self.signals[topic]=result
                    sn,reason=self.active_monitor.should_notify(topic,result["action"],result["confidence"])
                    logger.info(f"📡 {topic}: {result['action']} {result['confidence']}% notify={sn} reason={reason}")
                    if sn:
                        iu=(result["action"]!="HOLD" and result["confidence"]>=self.notification_mgr.urgent_confidence)
                        if iu: self.notifier.send_urgent_signal_notification(topic,result)
                        else: self.notifier.send_regular_signal_notification(topic,result)
                        self.active_monitor.update_signal(topic,result["action"],result["confidence"])
                        self.active_monitor.mark_notified(topic)
            except asyncio.CancelledError: break
            except Exception as e: logger.error(f"❌ fast_monitor_loop: {e}",exc_info=True); await asyncio.sleep(60)


# =============================================================================
# MAIN
# =============================================================================

async def main():
    logger.info("🚀 Trading Bot v7.5 — МТФ (15m, 30m, 4h + 1d)")
    ib=float(os.getenv("INITIAL_BALANCE","10000"))
    interval=int(os.getenv("CHECK_INTERVAL_MINUTES","60"))
    bot=TradingBot(ib)
    logger.info(f"⏱️ Цикл: {interval} мин | 🔔 24/7")

    async def main_loop():
        count=0
        while True:
            try:
                await bot.run_cycle(); count+=1
                logger.info(f"⏳ Следующий через {interval} мин #{count}")
                await asyncio.sleep(interval*60)
            except asyncio.CancelledError: break
            except Exception as e: logger.error(f"❌ main_loop: {e}",exc_info=True); await asyncio.sleep(60)

    mt=asyncio.create_task(main_loop())
    ft=asyncio.create_task(bot.fast_monitor_loop())
    try:
        done,pending=await asyncio.wait([mt,ft],return_when=asyncio.FIRST_COMPLETED)
        for t in pending: t.cancel()
        for t in pending:
            try: await t
            except asyncio.CancelledError: pass
    except KeyboardInterrupt: logger.info("👋 Остановка")
    finally:
        for t in [mt,ft]:
            if not t.done(): t.cancel()
        await asyncio.gather(mt,ft,return_exceptions=True)
        logger.info("👋 Бот остановлен")

if __name__=="__main__":
    try: asyncio.run(main())
    except KeyboardInterrupt: logger.info("👋 Стоп")
    except Exception as e: logger.error(f"❌ Fatal: {e}",exc_info=True)
