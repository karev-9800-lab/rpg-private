#!/bin/python3

import telebot
from telebot import types
import os
import time

bot = telebot.TeleBot("5123779964:AAGUVYAfC_7ml6bC266ab9CPmesV6qBHR0g")
i = 1

while i > -1:
    os.system("/media/nextcloud/projects/cpunotify/cpu.sh")
    file = open('/media/nextcloud/projects/cpunotify/cpu_temp', 'r')
    te = file.read()
    te = int(te)


    t = int('70')
    #print(type(t))
    
    if te > t:
        bot.send_message(935991394, 'Orange-серверная, температура зашкаливает: ' + str(te) + '°C')
    #else:
        #bot.send_message(935991394, 'Все ок')
        #print('Температура в норме')
    time.sleep(5)
