import os, re, logging, requests
from dotenv import load_dotenv
load_dotenv()
logging.basicConfig(level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(name)s | %(message)s')
log = logging.getLogger("assistant")

from rpg_system.llm import LLM
from rpg_system.memory import Memory
from rpg_system.conversation import Engine
from ai_engine import AIEngine
from task_manager import TaskManager
from command_parser import CommandParser
from ntfy_listener import NtfyListener

def make_send():
    base = os.getenv("NTFY_URL", "http://ntfy:2586").rstrip("/")
    topic = os.getenv("NTFY_TOPIC", "rpg_hero")
    def send(text, title="RPG"):
        headers = {"Title": re.sub(r"[^\x00-\x7F]+", "", title).strip() or "RPG",
                   "Tags": "bot", "Priority": "3"}
        try:
            requests.post(f"{base}/{topic}", data=text.encode("utf-8"),
                          headers=headers, timeout=20, verify=False)
        except Exception as e:
            log.error("ntfy send: %s", e)
    return send

def main():
    log.info("🤖 Ассистент v2: каскад + память + чат")
    send = make_send()
    llm = LLM()
    mem = Memory(llm)
    legacy = CommandParser(AIEngine(), TaskManager(), None, send)
    engine = Engine(llm, mem, send, legacy=legacy, topic=os.getenv("NTFY_TOPIC", "rpg_hero"))
    log.info("🧠 brain=%s worker=%s reflex=%s", llm.brain, llm.worker, llm.reflex)
    import threading
    from rpg_system.sync_tasks import sync_loop
    threading.Thread(target=sync_loop, daemon=True).start()
    log.info("🔄 Sync CalDAV→DB запущен (каждые 15 мин)")
    NtfyListener(on_message=engine.handle).listen()

if __name__ == "__main__":
    main()
