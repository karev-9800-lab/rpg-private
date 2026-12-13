#!/bin/bash

echo 'В ПРОЦЕССЕ' > statusSqlDump && sshpass -p 'prrt11253' mysqldump -u root -p nextclouddb > nextclouddb_$(date +%d.%m.%Y).sql && echo 'Базу nc забекапил' > statusSqlDump || echo 'Черт, какую-то ошибку словил при бекапе базы' > statusSqlDump 
sudo -u prrt /mnt/nextcloud/projects/bak.project/bot.py

echo 'Сейчас бекаплю папку data' > statusData && sudo tar cvf /mnt/nextcloud_data_$(date +%d.%m.%Y).tar /mnt/nextcloud/data/ && echo 'Папку data забекапил' > statusData || echo 'Бл, что-то пошло не по плану при бекапе data' > statusData
sudo -u prrt /mnt/nextcloud/projects/bak.project/bot.py

echo 'Сейчас бекаплю папку projects' > statusProjects && sudo tar cvjf projects_$(date +%d.%m.%Y).tar /mnt/nextcloud/projects/{cpunotify,invest,matrixbot,opros,tgbot,tgbot.bk,vkbot,wifivpn} && echo 'Папку projects забекапил' > statusProjects || echo 'Ну пиздец, ошибка projects' > statusProjects
mv /mnt/nextcloud_data_* /mnt/nextcloud/projects/bak.project/

sudo -u prrt /mnt/nextcloud/projects/bak.project/bot.py
