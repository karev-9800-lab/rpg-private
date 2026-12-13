#!/usr/bin/env python3
import asyncio
import importlib
import logging
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

# Настройка логов
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Список ботов для запуска
BOTS = [
    "bot1.main",      # Ожидается, что в bot1/main.py есть функция main()
    "bot2.main",
    "bot3.main",
]

async def run_bot(bot_path: str):
    """Запускает одного бота в асинхронном режиме"""
    try:
        logger.info(f"Запуск бота: {bot_path}")
        
        # Динамический импорт модуля
        module = importlib.import_module(bot_path)
        
        # Ищем функцию запуска (может называться main(), start(), run())
        if hasattr(module, 'main'):
            await module.main()
        elif hasattr(module, 'start'):
            await module.start()
        elif hasattr(module, 'run'):
            await module.run()
        else:
            raise AttributeError(f"В {bot_path} не найдена функция main/start/run")
            
    except Exception as e:
        logger.error(f"Ошибка при запуске {bot_path}: {e}")
        raise

async def main():
    """Запускает всех ботов параллельно"""
    logger.info(f"Запуск {len(BOTS)} ботов...")
    
    # Создаем задачи для каждого бота
    tasks = [asyncio.create_task(run_bot(bot)) for bot in BOTS]
    
    # Ждем их все (они будут работать вечно)
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Получен сигнал остановки, завершаем работу...")
        sys.exit(0)
