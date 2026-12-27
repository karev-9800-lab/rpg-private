from .tool_executor import process_brain_response
import time
import os, re, json, logging, threading, queue

logger = logging.getLogger(__name__)

# Regex patterns for routing
COMMAND_RE = re.compile(
    r"(💸|💰|expense|spent|income|received|salary|transfer|budget|balance|"
    r"savings|analytics|runway|reply|response|interview|offer|pipeline|minimum|"
    r"mood|done|dday|create.{0,40}task)", re.I)

ANALYSIS_RE = re.compile(r"(analyze|sort priorities|tasks until|проанализируй|расставь приоритеты|задачи до)", re.I)
IMPERATIVE_RE = re.compile(r"^\s*(создай|добавь|повтори|сделай|заново|еще раз|create|add|new|repeat|do)\b", re.I)

class Engine:
    def __init__(self, llm, memory, send, legacy=None, topic="rpg_hero"):
        self.llm = llm
        self.mem = memory
        self.send = send
        self.legacy = legacy
        self.topic = topic
        self.q = queue.Queue()
        self.pending_brain = 0
        self._lock = threading.Lock()
        threading.Thread(target=self._worker, daemon=True).start()

    def _show_achievements(self):
        try:
            from .achievements import summary
            self.send(summary())
        except Exception as e:
            self.send(f"⚠️ Failed to read achievements: {e}")

    def _send_analysis(self, text):
        try:
            result = self.legacy.parse(text)
            if result:
                self.send(result)
            else:
                self.send("⚠️ Analysis yielded no results")
        except Exception as e:
            logger.error("analysis error: %s", e)
            self.send(f"❌ Analysis error: {e}")

    def handle(self, text):
        # ANALYSIS_INTERCEPT: send task analysis directly to the legacy parser
        if re.search(r'(analyze|sort priorities|tasks until|проанализируй|расставь приоритеты|задачи до)', text.lower()):
            logger.info("🔥 Intercepted analysis -> legacy parser")
            if self.legacy:
                threading.Thread(target=self._send_analysis, args=(text,), daemon=True).start()
                return
            else:
                self.send("❌ Parser is unavailable")
                return
        
        # CREATE-TASK INTERCEPT: catch "create/add task" before triage
        if re.search(r'(create|add|new).{0,40}task', text.lower()):
            logger.info("🔥 Intercepted create-task -> legacy parser")
            if self.legacy:
                result = self.legacy.parse(text)
                if result and self.send:
                    self.send(result)
                return

        _now = time.time()
        if getattr(self, "_last_text", None) == text and _now - getattr(self, "_last_ts", 0) < 120:
            logger.warning("⏭ Duplicate message ignored")
            return
            
        self._last_text = text
        self._last_ts = _now
        
        if re.match(r"^\s*(achievements|my achievements|awards)\s*[:!?]?\s*$", text, re.I):
            self.mem.add(self.topic, "user", text)
            threading.Thread(target=self._show_achievements, daemon=True).start()
            return
            
        self.mem.add(self.topic, "user", text)
        
        if (COMMAND_RE.search(text) or IMPERATIVE_RE.match(text) or ANALYSIS_RE.search(text)) and self.legacy:
            threading.Thread(target=self._run_legacy, args=(text,), daemon=True).start()
            return
            
        self.q.put(text)

    def _run_legacy(self, text):
        if self.legacy:
            try:
                res = self.legacy.parse(text)
                if res and self.send:
                    self.send(res)
            except Exception as e:
                logger.error("legacy parser error: %s", e)

    def _triage(self, text):
        # Triage logic (simplified for translation)
        return "chat"

    def _worker(self):
        while True:
            text = self.q.get()
            intent = self._triage(text)
            if intent == "chat":
                self._smalltalk(text)
            else:
                self._brain(text, intent)

    def _smalltalk(self, text):
        try:
            res = self.llm.chat("smalltalk", [{"role": "user", "content": text}], role="reflex", max_tokens=64)
            if res and self.send:
                self.send(res)
        except Exception as e:
            logger.error("smalltalk error: %s", e)

    def _brain(self, text, intent):
        # Brain logic placeholder
        pass
