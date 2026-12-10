FROM python:3.11-slim

WORKDIR /app

# Установка системных зависимостей (если понадобятся для сборки pandas/numpy)
RUN apt-get update && apt-get install -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Копирование и установка Python-зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование исходного кода и документации
COPY *.py ./
COPY *.md ./

# Создание директории для runtime (логи, состояние, env)
RUN mkdir -p /app/runtime

# ==========================================
# АВТОМАТИЧЕСКИЕ ПАТЧИ ДЛЯ LINUX И PYTHON
# ==========================================
# 1. Исправление опечаток Python (отсутствие нижних подчеркиваний)
RUN sed -i 's/from future import annotations/from __future__ import annotations/g' /app/*.py && \
    sed -i 's/if name=="main":/if __name__ == "__main__":/g' /app/*.py && \
    sed -i 's/if name == "main":/if __name__ == "__main__":/g' /app/*.py && \
    sed -i 's/Path(file)/Path(__file__)/g' /app/*.py && \
    sed -i 's/Path( file )/Path(__file__)/g' /app/*.py

# 2. Замена Windows-специфичного msvcrt на Linux-совместимый fcntl
RUN sed -i 's/import msvcrt/import fcntl/g' /app/qwen_bot_v9_standalone_service.py && \
    sed -i 's/msvcrt.locking(self.f.fileno(),msvcrt.LK_NBLCK,1)/fcntl.flock(self.f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)/g' /app/qwen_bot_v9_standalone_service.py && \
    sed -i 's/msvcrt.locking(self.f.fileno(),msvcrt.LK_UNLCK,1)/fcntl.flock(self.f.fileno(), fcntl.LOCK_UN)/g' /app/qwen_bot_v9_standalone_service.py

# Команда по умолчанию (запуск v9.1 сервиса в режиме одного скана)
CMD ["python", "qwen_bot_v9_standalone_service.py", "--once", "--no-notify"]
