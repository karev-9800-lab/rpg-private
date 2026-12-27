import os, time, logging, threading, requests
logger = logging.getLogger(__name__)
_GLOBAL_LOCK = threading.Lock()

class LLM:
    """Один поток генерации на хост: N100 не переживёт параллельных вызовов."""
    def __init__(self):
        self.url = os.getenv("OLLAMA_URL", "http://ollama:11434").rstrip("/")
        self.reflex = os.getenv("MODEL_REFLEX", "qwen2.5:1.5b")
        self.worker = os.getenv("MODEL_WORKER", "qwen2.5:3b")
        self.brain  = os.getenv("MODEL_BRAIN",  "qwen3.5:9B")
        self.threads = int(os.getenv("LLM_NUM_THREADS", "4"))
        self.keep_alive = os.getenv("LLM_KEEP_ALIVE", "10m")
        self.think = os.getenv("LLM_THINK", "off").lower() in ("on", "true", "1")
        self._lock = _GLOBAL_LOCK

    def ctx(self, role):
        return int(os.getenv(f"LLM_CTX_{role.upper()}", "2048"))

    def chat(self, model, messages, role="worker", max_tokens=200,
             temperature=0.6, timeout=600):
        payload = {
            "model": model, "messages": messages, "stream": False,
            "keep_alive": self.keep_alive,
            "options": {"num_thread": self.threads, "num_ctx": self.ctx(role),
                        "num_predict": max_tokens, "temperature": temperature},
        }
        if not self.think:
            payload["think"] = False
        with self._lock:
            t0 = time.time()
            try:
                r = requests.post(f"{self.url}/api/chat", json=payload, timeout=timeout)
                if r.status_code == 400 and "think" in payload:
                    payload.pop("think")
                    r = requests.post(f"{self.url}/api/chat", json=payload, timeout=timeout)
                r.raise_for_status()
                d = r.json()
                txt = (d.get("message") or {}).get("content", "").strip()
                ec, ed = d.get("eval_count", 0), d.get("eval_duration", 1) or 1
                pc, pd = d.get("prompt_eval_count", 0), d.get("prompt_eval_duration", 1) or 1
                logger.info("🤖 %s | prefill %d tok @ %.1f t/s | gen %d tok @ %.1f t/s | %.1fs",
                            model, pc, pc / (pd / 1e9), ec, ec / (ed / 1e9), time.time() - t0)
                return txt
            except Exception as e:
                logger.error("LLM error (%s): %s", model, e)
                return None
