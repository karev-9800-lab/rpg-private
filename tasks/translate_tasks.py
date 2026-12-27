import os, caldav, requests, urllib3, logging, time
urllib3.disable_warnings()
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
log = logging.getLogger('translator')

NC_URL = os.getenv('NEXTCLOUD_URL', 'https://nextcloud_app/remote.php/dav/')
NC_USER = os.getenv('NEXTCLOUD_USER', 'karev')
NC_PASS = os.getenv('NEXTCLOUD_PASS', '')
OLLAMA_URL = 'http://ollama:11434/api/generate'
MODEL = 'qwen2.5:3b'

def translate_text(text):
    prompt = f"Translate this task title from Russian to English. Keep it concise. Return ONLY the translated text.\n\nText: {text}"
    payload = {"model": MODEL, "prompt": prompt, "stream": False, "options": {"temperature": 0.1}}
    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=120)
        resp.raise_for_status()
        return resp.json().get("response", "").strip()
    except Exception as e:
        log.error(f"Ollama error: {e}")
        return None

def main():
    log.info("Connecting to Nextcloud CalDAV...")
    client = caldav.DAVClient(url=NC_URL, username=NC_USER, password=NC_PASS, ssl_verify_cert=False)
    principal = client.principal()
    calendars = principal.calendars()
    log.info(f"Found {len(calendars)} calendars.")
    
    translated_count = 0
    
    for target_cal in calendars:
        cal_name = target_cal.get_display_name()
        log.info(f"--- Processing calendar: {cal_name} ---")
        try:
            todos = target_cal.todos(include_completed=False)
            for todo in todos:
                try:
                    vobj = todo.vobject_instance
                    old_title = str(vobj.vtodo.summary.value)
                    if any('\u0400' <= c <= '\u04FF' for c in old_title):
                        log.info(f"Translating: {old_title}")
                        new_title = translate_text(old_title)
                        if new_title and new_title != old_title:
                            vobj.vtodo.summary.value = new_title
                            todo.save()
                            log.info(f"✅ Updated: {new_title}")
                            translated_count += 1
                            time.sleep(1)
                except Exception as e:
                    log.error(f"Error processing task: {e}")
        except Exception as e:
            log.error(f"Error accessing calendar {cal_name}: {e}")
            
    log.info(f"🎉 Finished! Translated {translated_count} tasks across all calendars.")

if __name__ == '__main__':
    main()
