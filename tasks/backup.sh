#!/bin/bash
BACKUP_DIR="/mnt/nextcloud/docker/tasks/backups"
mkdir -p $BACKUP_DIR
docker exec rpg_postgres pg_dump -U rpg_user rpg_stats > $BACKUP_DIR/rpg_stats_$(date +%Y%m%d_%H%M%S).sql
# Оставляем только последние 30 бэкапов
ls -tp $BACKUP_DIR/*.sql | tail -n +31 | xargs -r rm
