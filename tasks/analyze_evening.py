#!/usr/bin/env python3
import logging, os
from dotenv import load_dotenv
load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s|%(levelname)s|%(message)s')

def main():
    from rpg_system.db_manager import DBManager
    from rpg_system.ai_analyst import AIAnalyst
    from rpg_system.notifier import Notifier
    db = DBManager(os.getenv('DB_HOST','postgres'), os.getenv('DB_NAME','rpg_stats'),
                   os.getenv('DB_USER','rpg_user'), os.getenv('DB_PASS',''), int(os.getenv('DB_PORT','5432')))
    with db.get_connection() as conn:
        ai = AIAnalyst(ollama_url=os.getenv('OLLAMA_URL','http://ollama:11434'))
        recap = ai.evening_recap(conn)
        if recap:
            Notifier().send("🌙 Итоги дня", recap, 3, ['moon','brain'])
            ai.save_insight(conn, 'evening_recap', recap, ai.collect_daily_stats(conn))
            logging.info("✅ Вечерний анализ отправлен")

if __name__ == "__main__": main()
