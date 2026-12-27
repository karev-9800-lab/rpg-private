import os, re, logging, requests
from tenacity import retry, stop_after_attempt, wait_exponential
logger = logging.getLogger(__name__)

class Notifier:
    def __init__(self, ntfy_url=None):
        self.url = ntfy_url or os.getenv('NTFY_URL','https://ntfy:2586/rpg_hero')

    @staticmethod
    def _clean(text):
        c = re.sub(r'[^\x00-\x7F]+','',text).strip()
        return c if c else "RPG-Alert"

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1,min=2,max=10))
    def send(self, title, message, priority=3, tags=None):
        headers = {'Title': self._clean(title), 'Priority': str(priority)}
        # ДОБАВЛЯЕМ тег 'bot', чтобы ассистент игнорировал эти сообщения
        all_tags = (tags or []) + ['bot']
        headers['Tags'] = ','.join(self._clean(t) for t in all_tags)
        try:
            r = requests.post(self.url, data=message.encode('utf-8'), headers=headers, timeout=10, verify=False)
            r.raise_for_status()
            logger.info(f"📢 Отправлено: {title[:50]}")
            return True
        except Exception as e:
            logger.error(f"❌ ntfy: {e}")
            raise
