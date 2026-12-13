#!/usr/bin/python3

import requests
from bs4 import BeautifulSoup as bs
import telebot
from telebot import types

token = '5583372416:AAECUkZHknpKEwnjLIOC84e9lfBKDWDOrL0'
bot = telebot.TeleBot('5583372416:AAECUkZHknpKEwnjLIOC84e9lfBKDWDOrL0')

headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/106.0.0.0 Safari/537.36'}
url = 'https://www.vbr.ru/crypto/xmr/'

def monero():
    global result
    p = requests.get(url)
    w = bs(p.text, "lxml")
    resultW = w.find('td', class_='rates-val').text.strip()
    result = resultW.replace(',', '.')
    rf = str(result) + '\n'

    file = open('/mnt/nextcloud/projects/invest/priseMonero', 'w')
    file.write(rf)
    result = str(result)

monero()

fileGalya = open('/mnt/nextcloud/projects/invest/prise', 'r')
galya = fileGalya.read()

bot.send_message(935991394, '$XMR: ' + result + '\n$SPCE: ' + galya)
