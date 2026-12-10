"""Главная точка входа: SSE listener + worker thread."""
import logging, threading, queue, time
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(name)s | %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger('assistant')

from ai_engine import AIEngine
from ntfy_listener import NtfyListener
from task_manager import TaskManager
from goal_decomposer import GoalDecomposer
from command_parser import CommandParser

def worker_loop(cmd_queue, ntfy, parser):
    """Воркер в отдельном потоке — обрабатывает команды."""
    logger.info("🔧 Worker запущен")
    while True:
        try:
            cmd = cmd_queue.get(timeout=1)
        except queue.Empty:
            continue
        try:
            ntfy.send_response("⏳ Обрабатываю команду...", title="Статус", priority=2)
            response = parser.process(cmd)
            ntfy.send_response(response)
        except Exception as e:
            logger.error(f"Ошибка worker: {e}")
            ntfy.send_response(f"❌ Ошибка: {str(e)[:100]}")

def main():
    logger.info("=" * 60)
    logger.info("🤖 ИИ-АССИСТЕНТ (SSE + Worker Thread)")
    logger.info("=" * 60)

    ai = AIEngine()
    tm = TaskManager()
    gd = GoalDecomposer(ai, tm)
    
    # Сначала создаём ntfy и очередь
    cmd_queue = queue.Queue(maxsize=20)
    ntfy = NtfyListener(cmd_queue)
    
    # Теперь ntfy существует, можно безопасно передать ntfy.send_response
    parser = CommandParser(ai, tm, gd, notify=ntfy.send_response)

    logger.info(f"📡 Топик: {ntfy.topic} (SSE)")
    logger.info(f"🤖 Fast model: {ai.fast_model}")

    # Запуск worker в отдельном потоке
    worker_thread = threading.Thread(
        target=worker_loop,
        args=(cmd_queue, ntfy, parser),
        daemon=True
    )
    worker_thread.start()

    # Основной поток — SSE стрим (блокирующий)
    try:
        ntfy.start_stream()
    except KeyboardInterrupt:
        logger.info("🛑 Остановка")
        ntfy.stop()

if __name__ == "__main__":
    main()
