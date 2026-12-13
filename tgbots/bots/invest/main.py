#!/usr/bin/python3

import requests
from bs4 import BeautifulSoup as bs
import telebot
from telebot import types
import time
import os

token = '5583372416:AAECUkZHknpKEwnjLIOC84e9lfBKDWDOrL0'
bot = telebot.TeleBot('5583372416:AAECUkZHknpKEwnjLIOC84e9lfBKDWDOrL0')

#headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:97.0) Gecko/20100101 Firefox/97.0'}
headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/106.0.0.0 Safari/537.36'}
url = 'https://www.marketwatch.com/investing/stock/spce'

i = 1

bot.send_message(935991394, 'Если что, бро, я перезапустился')

try:
    def galya():
        global result
        p = requests.get(url)
        w = bs(p.text, "lxml")
        resultW = w.find('bg-quote', class_='value').text.strip()
        result = resultW.replace(',', '.')
        rf = str(result) + '\n'

        file = open('/mnt/nextcloud/projects/invest/prise', 'w')
        file.write(rf)
        file.close()
        result = float(result)

    while i > -1:
        galya()

        a = float(7.1)
        b = float(3.1)

        if result > a:
            bot.send_message(935991394, 'Курс Гали: ' + str(result) + '$. Галя то, подросла')
            time.sleep(1)

        elif result < b:
            bot.send_message(935991394, 'Курс Гали: ' + str(result) + '$. Галя то, упала')
            time.sleep(1)


        time.sleep(300)

except Exception:
    print('Ошибка')
    bot.send_message(935991394, 'Бро, я тут ошибку поймал, глянь по-братски')
