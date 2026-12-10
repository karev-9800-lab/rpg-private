"""SSE-подписка на ntfy с защитой от повторов и самообработки."""
import os, json, time, logging, re, queue
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
logger = logging.getLogger(__name__)


class NtfyListener:
    def __init__(self, cmd_queue: queue.Queue):
        self.url = os.getenv('NTFY_URL', 'https://ntfy:2586')
        self.topic = os.getenv('NTFY_TOPIC', 'rpg_hero')
        self.base_url = f"{self.url}/{self.topic}"
        self.cmd_queue = cmd_queue
        self.last_seen_id = None
        self.processed_ids = {}   # id -> True (ordered, bounded)
        self._stop = False

    @staticmethod
    def _clean_for_header(text):
        cleaned = re.sub(r'[^\x00-\x7F]+', '', text).strip()
        return cleaned or "RPG"

    def _remember(self, mid):
        if not mid:
            return
        self.processed_ids[mid] = True
        if len(self.processed_ids) > 500:
            self.processed_ids.pop(next(iter(self.processed_ids)))
        self.last_seen_id = mid

    def start_stream(self):
        logger.info(f"📡 SSE-стрим к {self.base_url}/sse")
        backoff = 1

        while not self._stop:
            try:
                # После обрыва продолжаем с последнего id — БЕЗ повторов
                params = {'since': self.last_seen_id or '10m'}
                r = requests.get(
                    f"{self.base_url}/sse",
                    params=params, stream=True, verify=False, timeout=3600)

                if r.status_code == 429:
                    logger.warning(f"⏳ 429, жду {backoff*30} сек")
                    time.sleep(backoff * 30)
                    backoff = min(backoff * 2, 16)
                    continue
                if r.status_code != 200:
                    logger.warning(f"ntfy {r.status_code}, reconnect {backoff} сек")
                    time.sleep(backoff)
                    backoff = min(backoff * 2, 60)
                    continue

                backoff = 1
                for line in r.iter_lines(decode_unicode=True):
                    if self._stop:
                        break
                    if not line or not line.startswith("data: "):
                        continue
                    data_str = line[6:].strip()
                    if data_str == "open":
                        continue
                    try:
                        self._handle_message(json.loads(data_str))
                    except json.JSONDecodeError:
                        continue

            except Exception as e:
                logger.error(f"Ошибка стрима: {e}, reconnect {backoff} сек")
                time.sleep(backoff)
                backoff = min(backoff * 2, 60)

    def _handle_message(self, msg):
        mid = msg.get('id')

        # 1. Повтор после реконнекта — пропускаем
        if mid and mid in self.processed_ids:
            return

        # 2. Свои сообщения — пропускаем
        tags = msg.get('tags') or []
        if 'bot' in tags or 'assistant' in tags:
            self._remember(mid)
            return

        # 3. Старые (>5 мин) — пропускаем
        if time.time() - msg.get('time', 0) > 300:
            self._remember(mid)
            return

        self._remember(mid)
        text = (msg.get('message') or '').strip()
        if text:
            logger.info(f"📥 Команда: {text[:80]}")
            self.cmd_queue.put(text)

    def send_response(self, text, title="Ассистент", priority=3, tags=None):
        clean_title = self._clean_for_header(title)
        headers = {
            'Title': clean_title,
            'Priority': str(priority),
            'Tags': ','.join((tags or []) + ['bot'])
        }
        for attempt in range(3):
            try:
                r = requests.post(self.base_url, data=text.encode('utf-8'),
                                  headers=headers, verify=False, timeout=10)
                if r.status_code == 429:
                    time.sleep(5 * (attempt + 1))
                    continue
                r.raise_for_status()
                logger.info(f"📤 Отправлено: {clean_title}")
                return
            except Exception as e:
                logger.error(f"Ошибка отправки ({attempt+1}): {e}")
                time.sleep(2)

    def stop(self):
        self._stop = True
