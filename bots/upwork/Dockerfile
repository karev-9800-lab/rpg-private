FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy

# Запрещаем пакетам задавать интерактивные вопросы
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Etc/UTC

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    xvfb x11vnc novnc websockify \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN patchright install chrome

COPY monitor.py login.py login.sh ./
RUN chmod +x login.sh

CMD ["python", "monitor.py"]
