FROM python:3.10-slim

WORKDIR /app

# Установка зависимостей системы
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Установка Python зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода
COPY trading_bot.py .

# Создание директории для логов
RUN mkdir -p /app/logs

# Запуск бота
CMD ["python", "-u", "trading_bot.py"]
