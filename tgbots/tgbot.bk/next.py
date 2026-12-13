#!/bin/python3

from webdav3.client import Client

options = {
 'webdav_hostname': "http://10.7.0.6/nextcloud/remote.php/dav/files/prrt/",
 'webdav_login':    "prrt",
 'webdav_password': "Prrt11253!prrt35211"
}
client = Client(options)
files1 = client.list('Музыка/Telegram')
print(files1)

client.upload_sync(remote_path='Музыка/Telegram/Papa Roach-Last Resort.mp3', local_path='/home/prrt/habr/Papa Roach-Last Resort.mp3')
print(files1)
