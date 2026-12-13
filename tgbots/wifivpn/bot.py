#!/bin/python3

import os
import telebot
from telebot import types

bot = telebot.TeleBot("5561366637:AAE06mqDHnn08lMH9Gbb37WlZ8TAp296IIU")

@bot.message_handler(content_types = ['text'])
def echo_message(message):
    if message.text == '/novpn':
        os.system('systemctl start wifinovpn.service')

    elif message.text == '/vpn':
        os.system('systemctl start wifi.service')

bot.polling(none_stop=True)
