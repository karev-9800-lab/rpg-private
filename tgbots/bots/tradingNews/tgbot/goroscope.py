#!/usr/bin/python3
# -*- coding: utf-8 -*-

import requests
from bs4 import BeautifulSoup as bs
import collections
import telebot
from telebot import types

bot = telebot.TeleBot("5123779964:AAGUVYAfC_7ml6bC266ab9CPmesV6qBHR0g")

headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:97.0) Gecko/20100101 Firefox/97.0'}


###vesi tommorow
urlp = 'https://horo.mail.ru/prediction/libra/tomorrow/'
p = requests.get(urlp)
w = bs(p.text, "lxml")

p = requests.get(urlp)
w = bs(p.text, "lxml")
#print(w)
goroscope = w.find('main', class_='e45a4c1552 be13d659a4 navigationContainer_7 dcced6f448').text.strip()
goroscope = str('Гороскоп для Весов на завтра\n' + goroscope)
print(goroscope)


bot.send_message(935991394, goroscope)
bot.send_message(1493700455, goroscope)

###telec tommorow
urlp = 'https://horo.mail.ru/prediction/taurus/tomorrow/'
p = requests.get(urlp)
w = bs(p.text, "lxml")

p = requests.get(urlp)
w = bs(p.text, "lxml")
#print(w)
goroscope = w.find('main', class_='e45a4c1552 be13d659a4 navigationContainer_2 dcced6f448').text.strip()
goroscope = str('Гороскоп для Тельцов на завтра\n' + goroscope)
print(goroscope)

bot.send_message(492029733, goroscope)
