#!/usr/bin/env python3
import logging, os, caldav
from dotenv import load_dotenv
load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s|%(levelname)s|%(message)s')
logger = logging.getLogger(__name__)

def main():
    logger.info("🎯 ИИ-ДЕКОМПОЗИЦИЯ ЦЕЛЕЙ")
    client = caldav.DAVClient(url=os.getenv('NEXTCLOUD_URL_ASSIST'),
        username=os.getenv('NEXTCLOUD_USER'), password=os.getenv('NEXTCLOUD_PASS'), ssl_verify_cert=False)
    tasks_cal = None
    for cal in client.principal().calendars():
        if cal.get_display_name() == "задачи":
            tasks_cal = cal; break
    if not tasks_cal:
        logger.error("❌ Календарь 'задачи' не найден"); return
    from rpg_system.ai_analyst import AIAnalyst
    from rpg_system.goal_analyzer import GoalAnalyzer
    from rpg_system.notifier import Notifier
    ai = AIAnalyst(ollama_url=os.getenv('OLLAMA_URL','http://ollama:11434'))
    analyzer = GoalAnalyzer(ai_analyst=ai, caldav_client=client)
    goals, subtasks = analyzer.analyze_and_decompose(tasks_cal)
    logger.info(f"📊 Целей: {goals}, Подзадач: {subtasks}")
    if subtasks > 0:
        Notifier().send("🎯 Цели декомпозированы",
            f"ИИ разбил {goals} целей на {subtasks} подзадач.", 3, ['target','brain'])

if __name__ == "__main__": main()
