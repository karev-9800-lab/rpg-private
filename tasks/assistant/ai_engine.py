import os, json, re, logging, requests

logger = logging.getLogger(__name__)

class AIEngine:
    def __init__(self):
        self.url = os.getenv('OLLAMA_URL', 'http://ollama:11434')
        self.model = os.getenv('OLLAMA_MODEL', 'qwen2.5:7b')
        self.fast_model = os.getenv('OLLAMA_FAST_MODEL', 'qwen2.5:3b')
        self.endpoint = f"{self.url}/api/chat"

    def chat(self, system_prompt, user_prompt, temperature=0.5,
             max_tokens=1024, model=None):
        model = model or self.model
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}],
            "stream": False,
            "options": {"temperature": temperature, "num_predict": max_tokens},
        }
        try:
            logger.info(f"🤖 Запрос к {model} (max_tokens={max_tokens})...")
            r = requests.post(self.endpoint, json=payload, timeout=600)
            r.raise_for_status()
            content = r.json().get("message", {}).get("content", "")
            logger.info(f"💬 Ответ ИИ ({len(content)} символов)")
            return content
        except Exception as e:
            logger.error(f"❌ Ошибка ИИ: {e}")
            return ""

    def parse_json(self, text):
        if not text:
            return None
        cleaned = re.sub(r'^```(?:json)?\s*', '', text.strip())
        cleaned = re.sub(r'\s*```$', '', cleaned)
        for pattern in [r'\{.*\}', r'\[.*\]']:
            m = re.search(pattern, cleaned, re.DOTALL)
            if m:
                try:
                    return json.loads(m.group())
                except json.JSONDecodeError:
                    continue
        logger.warning("⚠️ JSON не найден")
        return None
