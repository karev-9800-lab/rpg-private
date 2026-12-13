#!/usr/bin/python3

import telebot
from telebot import types
import random
import os

bot = telebot.TeleBot("5123779964:AAGUVYAfC_7ml6bC266ab9CPmesV6qBHR0g")

file1 = open('statusSqlDump', 'r')
file2 = open('statusData', 'r')
file3 = open('statusProjects', 'r')

f1 = file1.read()
f2 = file2.read()
f3 = file3.read()

fsum = 'Короче, ' + str(f1) + str(f2) + str(f3) + 'Ну как-то так, бро' 
#Вместо 12345678 нужно вписать свой id в telegram
bot.send_message(935991394, fsum)
#bot.send_message(, l)
file1.close()
file2.close()
file3.close()
