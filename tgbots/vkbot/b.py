#!/bin/python3

import vk_api
from vk_api import audio
import requests
from time import time
import os

# Path to download folder
dpath = '/media/nextcloud/projects/vkbot'

### This block uncommented if you want put email and
### password from keyboard
#email = raw_input("Email: ")
#password = getpass.getpass()

### This block for static email and password
###
email = '79649396571'
password = 'prrt11253'

bitrate = 1000
