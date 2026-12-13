#!/usr/bin/python3
# -*- coding: utf-8 -*-

import requests
from bs4 import BeautifulSoup as bs
import collections

svodka = []

headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:97.0) Gecko/20100101 Firefox/97.0'}

#urlp = 'https://yandex.ru/pogoda/maps/nowcast?utm_campaign=informer&utm_content=main_informer&utm_term=nowcast_link&utm_medium=web&utm_source=home&lat=45.03547&lon=38.975313&le_Lightning=1&ll=38.975313_45.035470&z=9'
urlp = 'https://yandex.ru/pogoda/ru-RU/details/auto?lat=45.03547&lon=38.975313&lang=ru&lang=ru&via=mf#29'
p = requests.get(urlp)
w = bs(p.text, "lxml")
print(w)


p = requests.get(urlp)
w = bs(p.text, "lxml")
#print(w)
for weather in w.find_all('div', class_='sc-72d65afc-1 dnVIyz'):
    now = weather.find('div', class_='sc-72d65afc-5 eGLuAs').text.strip()
    now = str(now) + ' C'
    print('Температура сейчас', now)

for opis in w.find_all('article', class_='sc-c09f1d2d-3 gWxzPL'):
    opis = opis.find('article', class_='sc-c09f1d2d-0 sc-c09f1d2d-1 cYtFlt ceupTy').text.strip()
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
    print(yesterday)
    yesterday = str(yesterday) + str('\n\n')
    print(yesterday)
    #svodka.append(yesterday)
    file = open('/mnt/nextcloud/projects/tgbot/weather', 'a')
    file.write(yesterday)

file.close()
