FROM python:3.11-slim

# cron для расписания + curl для healthcheck
RUN apt-get update && \
    apt-get install -y --no-install-recommends cron curl && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY rpg_system/ ./rpg_system/
COPY sync_tasks.py generate_weekly_tasks.py analyze_morning.py \
     analyze_evening.py analyze_goals.py ./

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

RUN mkdir -p /var/log/rpg

CMD ["/entrypoint.sh"]
