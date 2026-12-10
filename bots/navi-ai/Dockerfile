FROM python:3.11-slim

# Устанавливаем переменные окружения по умолчанию
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Копируем зависимости и устанавливаем их
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем скрипты
COPY . .

# По умолчанию контейнер ничего не делает постоянно, 
# скрипты будут запускаться по расписанию (cron) или вручную
CMD ["tail", "-f", "/dev/null"]
