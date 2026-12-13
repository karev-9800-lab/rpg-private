#!/usr/bin/python3
# -*- coding: utf-8 -*-

import requests
from bs4 import BeautifulSoup as bs
import collections

svodka = []

headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:97.0) Gecko/20100101 Firefox/97.0'}

urlp = 'https://yandex.ru/pogoda/maps/nowcast?utm_campaign=informer&utm_content=main_informer&utm_term=nowcast_link&utm_medium=web&utm_source=home&lat=45.03547&lon=38.975313&le_Lightning=1&ll=38.975313_45.035470&z=9'

p = requests.get(urlp)
w = bs(p.text, "lxml")
#print(w)
urlp = 'https://yandex.ru/pogoda/maps/nowcast?utm_campaign=informer&utm_content=main_informer&utm_term=nowcast_link&utm_medium=web&utm_source=home&lat=45.03547&lon=38.975313&le_Lightning=1&ll=38.975313_45.035470&z=9'

p = requests.get(urlp)
w = bs(p.text, "lxml")
#print(w)
for weather in w.find_all('div', class_='weather-maps-fact__temp'):
    now = weather.find('span', class_='temp__value temp__value_with-unit').text.strip()
    now = str(now) + ' C'
    print('Температура сейчас', now)

for opis in w.find_all('div', class_='weather-maps-fact'):
    opis = opis.find('div', class_='weather-maps-fact__nowcast-alert').text.strip()
    print(opis)
######
urlp = 'https://yandex.ru/pogoda/?lat=45.03547&lon=38.975313'

p = requests.get(urlp)
w = bs(p.text, "lxml")
#print(w)
result = str(now) + ' ' + str(opis) + str ('\n\n')
file = open('/mnt/nextcloud/projects/tgbot/weather', 'w')
file.write(result)
for weather in w.find_all('div', class_='title-icon title-icon_without-content'):
    yesterday = weather.find('div', class_='title-icon__text').text.strip()
    yesterday = str(yesterday) + str('\n\n')
    #svodka.append(yesterday)
    file = open('/mnt/nextcloud/projects/tgbot/weather', 'a')
    file.write(yesterday)

file.close()
