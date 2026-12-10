FROM nextcloud:latest

# Устанавливаем ffmpeg для превью видео
RUN apt-get update && \
    apt-get install -y ffmpeg && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Копируем сертификаты
COPY certs/nextcloud.crt /etc/ssl/certs/
COPY certs/nextcloud.key /etc/ssl/private/

# Копируем конфигурацию SSL из папки certs
COPY certs/default-ssl.conf /etc/apache2/sites-available/default-ssl.conf

# Включаем SSL модуль и сайт
RUN a2enmod ssl && \
    a2ensite default-ssl

EXPOSE 443
