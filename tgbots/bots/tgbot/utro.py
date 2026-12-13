#!/usr/bin/python3

import telebot
from telebot import types
import random
import os

bot = telebot.TeleBot("5123779964:AAGUVYAfC_7ml6bC266ab9CPmesV6qBHR0g")

#list = ['Лерусенок', 'Красотка', 'Валерия Николаевна', 'Леруся', 'Солнышко', 'Коалка']
list = random.SystemRandom().choice(['Лерусенок! ', 'Красотка! ', 'Валерия Николаевна! ', 'Леруся! ', 'Солнышко! ', 'Коалка! '])
listpoz = random.SystemRandom().choice(['Проснись и пой!', 'Добра тебе!', 'Будь добрее!'])

os.system('/mnt/nextcloud/projects/tgbot/w.py')
file = open('weather', 'r')
w = file.read()
#p = file1.read()
e = 'Доброго утра! Бро, проснись и пой! \n \nСейчас в Краснодаре ' + str(w) + '.\nПродуктивного дня!'
l = 'Доброго утра, ' + str(list) + str(listpoz) + ' \n \nСейчас в Краснодаре ' + str(w) + '.\nПродуктивного дня!'

#Вместо 12345678 нужно вписать свой id в telegram
bot.send_message(935991394, e)
bot.send_message(492029733, l)
#bot.send_message(, l)
file.close()
