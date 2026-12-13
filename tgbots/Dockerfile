FROM python:3.12-slim

WORKDIR /app

# Устанавливаем все зависимости для всех ботов
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем всех ботов
COPY bots/ ./bots/
COPY launcher.py .

# Запускаем лаунчер
CMD ["python", "launcher.py"]
