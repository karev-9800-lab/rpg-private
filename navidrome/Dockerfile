# Используем официальный образ с поддержкой плагинов
FROM ghcr.io/hotio/lidarr:pr-plugins

# Переключаемся на root для установки пакетов
USER root

# Устанавливаем FFmpeg и необходимые зависимости (Alpine)
RUN apk add --no-cache \
    ffmpeg \
    && rm -rf /var/cache/apk/*

# Проверяем, что FFmpeg установлен (запускаем от root)
RUN ffmpeg -version
