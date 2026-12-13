#!/bin/python3

import telebot
from telebot import types

bot = telebot.TeleBot("5123779964:AAGUVYAfC_7ml6bC266ab9CPmesV6qBHR0g")

file = open('weather', 'r')
w = file.read()
#p = file1.read()
e = 'Доброго утра! Бро, проснись и пой! \n \nСейчас в Краснодаре ' + str(w) + '.\nПродуктивного дня!'
#Вместо 12345678 нужно вписать свой id в telegram
bot.send_message(935991394, e)
file.close()
