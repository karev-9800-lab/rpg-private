#!/usr/bin/python3

import simplematrixbotlib as botlib
from cryptography.fernet import Fernet
import warnings
from cryptography.utils import CryptographyDeprecationWarning
warnings.filterwarnings("ignore", category=CryptographyDeprecationWarning)


creds = botlib.Creds("http://10.8.0.4:8008", "bot", "qwertyuioplkjhgfdsa#@!")
bot = botlib.Bot(creds)
PREFIX = '!'
@bot.listener.on_message_event
async def echo(room, message):
    """
    Example command that "echoes" arguements.
    Usage:
    example_user- !echo say something
    echo_bot- say something
    """
    match = botlib.MessageMatch(room, message, bot, PREFIX)


