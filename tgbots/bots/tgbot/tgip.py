#!/usr/bin/python3.9

import telebot
from telebot import types

bot = telebot.TeleBot("5123779964:AAGUVYAfC_7ml6bC266ab9CPmesV6qBHR0g")

file = open('ip', 'r')
w = file.read()
e = 'Ку, твой ip сейчас ' + str(w)

bot.send_message(935991394, e)
file.close()
