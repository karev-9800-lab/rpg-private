#!/usr/bin/python3

from telethon import TelegramClient, events, sync

# These example values won't work. You must get your own api_id and
# api_hash from https://my.telegram.org, under API Development.
api_id = 15899361
api_hash = 'b043553884606e78318a0480daae57dd'

client = TelegramClient('session_name', api_id, api_hash)
client.start()       
