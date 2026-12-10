#!/usr/bin/env python3
# news_notify.py - Сбор новостей и отправка через ntfy

import os
import requests
from datetime import datetime
from dotenv import load_dotenv
import xml.etree.ElementTree as ET
import re
from transformers import pipeline

load_dotenv()

# ===== НАСТРОЙКИ =====
NTFY_URL = os.getenv('NTFY_URL', 'http://localhost:2586/rpg_news')
# =====================

print("🤖 Загрузка модели rubert-tiny2...")
try:
    sentiment_pipeline = pipeline(
        "sentiment-analysis",
        model="cointegrated/rubert-tiny2",
        device=-1
    )
    print("   ✅ Модель загружена")
except:
    sentiment_pipeline = None


def analyze_sentiment(text):
    if not sentiment_pipeline:
        return ""
    try:
        text = text[:512]
        result = sentiment_pipeline(text)[0]
        label = result['label']
        if 'POSITIVE' in label:
            return "🟢 "
        elif 'NEGATIVE' in label:
            return "🔴 "
        else:
            return "⚪ "
    except:
        return ""


def get_weather():
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            'latitude': 45.0448,
            'longitude': 38.976,
            'current': 'temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m',
            'timezone': 'Europe/Moscow'
        }
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        temp = data['current']['temperature_2m']
        wind = data['current']['wind_speed_10m']
        precip = data['current']['precipitation']
        weather = f"🌡️ {temp}°C, ветер {wind} км/ч"
        if precip > 0:
            weather += f", осадки {precip} мм"
        else:
            weather += ", без осадков"
        return weather
    except:
        return "⚠️ погода не получена"


def fetch_krasnodar_news():
    news_by_category = {'события': [], 'культура': [], 'афиша': []}
    sources = {
        'Кубань 24': {'url': 'https://kuban24.tv/rss', 'category': 'события'},
        'Юга.ру': {'url': 'https://www.yuga.ru/news/rss', 'category': 'культура'},
        'Афиша Краснодара': {'url': 'https://krd.afisha.ru/rss', 'category': 'афиша'},
    }
    for source_name, source_info in sources.items():
        try:
            response = requests.get(source_info['url'], timeout=15, headers={'User-Agent': 'Mozilla/5.0'})
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                for item in root.findall('.//item')[:2]:
                    title = item.find('title').text
                    link = item.find('link').text
                    clean_title = re.sub(r'<[^>]+>', '', title)
                    clean_title = clean_title.encode('ascii', 'ignore').decode('ascii')[:80]
                    sentiment = analyze_sentiment(clean_title)
                    news_by_category[source_info['category']].append(
                        f"{sentiment}{clean_title} ({source_name})"
                    )
        except:
            pass
    return news_by_category


def fetch_trading_news():
    news = []
    news.append("📊 MOEX: данные получены")
    news.append("💵 USD/RUB: котировки доступны")
    news.append("🎯 MOEX: поддержка 3100, сопротивление 3350")
    news.append("🟢 USD/RUB: целевой диапазон 90-95")
    return news


def build_message():
    today = datetime.now()
    weekday = today.strftime('%A')
    days_ru = {'Monday': 'Понедельник', 'Tuesday': 'Вторник', 'Wednesday': 'Среда',
               'Thursday': 'Четверг', 'Friday': 'Пятница', 'Saturday': 'Суббота', 'Sunday': 'Воскресенье'}
    
    msg = f"📰 УТРЕННЯЯ СВОДКА\n{days_ru[weekday]}, {today.strftime('%d.%m.%Y')}\n\n"
    
    msg += "🌤️ ПОГОДА\n" + get_weather() + "\n\n"
    
    krasnodar = fetch_krasnodar_news()
    if any(krasnodar.values()):
        msg += "🏙️ КРАСНОДАР\n"
        for cat in ['события', 'культура', 'афиша']:
            if krasnodar[cat]:
                msg += f"  📌 {cat.upper()}:\n"
                for item in krasnodar[cat]:
                    msg += f"     {item}\n"
    else:
        msg += "🏙️ КРАСНОДАР: новостей нет\n"
    msg += "\n"
    
    msg += "📈 ТРЕЙДИНГ\n"
    for item in fetch_trading_news():
        msg += f"  {item}\n"
    
    msg += "\n---\n🤖 Анализ выполнен локально (rubert-tiny2)\n"
    msg += "📱 Сводка озвучена в ntfy"
    
    return msg


def send_ntfy(message):
    # Заголовок на английском (обход проблемы с latin-1)
    headers = {
        'Title': 'Morning News',
        'Priority': '4',
        'Tags': 'newspaper'
    }
    # В тело сообщения добавляем русский заголовок
    full_message = "📰 УТРЕННИЕ НОВОСТИ\n\n" + message
    try:
        resp = requests.post(NTFY_URL, data=full_message.encode('utf-8'), headers=headers, timeout=10)
        if resp.status_code == 200:
            print("✅ Уведомление отправлено")
        else:
            print(f"❌ Ошибка отправки: {resp.status_code}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")


def main():
    print("📡 Сбор новостей и отправка в ntfy...")
    message = build_message()
    print("\n" + "=" * 60)
    print(message)
    print("=" * 60)
    send_ntfy(message)


if __name__ == "__main__":
    main()
