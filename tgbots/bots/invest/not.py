#!/usr/bin/python3

import telebot
from telebot import types

token = '5583372416:AAECUkZHknpKEwnjLIOC84e9lfBKDWDOrL0'
bot = telebot.TeleBot('5583372416:AAECUkZHknpKEwnjLIOC84e9lfBKDWDOrL0')

file = open('prise', 'r')
w = file.read()
print(w)
bot.send_message(935991394, 'Цена Гали: ' + str(w) + '$')
