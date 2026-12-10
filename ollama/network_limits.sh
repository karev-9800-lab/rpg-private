#!/bin/bash
# Ограничение скорости для оllama внутри контейнера

SPEED_LIMIT=${OLLAMA_SPEED:-3000}  # по умолчанию 500 кбит/с (можно изменить через переменную окружения)

# Удалить старые правила, если они есть
tc qdisc del dev ollama-eth0 root 2>/dev/null || true

# Добавить новый tc-фильтр
tc qdisc add dev ollama-eth0 root handle 1: htb
tc class add dev ollama-eth0 parent 1: classid 1:1 htb rate ${SPEED_LIMIT}kbit ceil ${SPEED_LIMIT}kbit cburst 5Mbit

# Применить изменения
echo "Speed limit set to ${SPEED_LIMIT} kbit/s on ollama container using tc"
