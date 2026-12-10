#!/bin/bash
# Ограничение скорости для ollama через iptables

SPEED_LIMIT=${OLLAMA_SPEED:-500}  # по умолчанию 500 кбит/с

# Удалить старые правила, если они есть
iptables -t filter -D FORWARD -d ${OLLAMA_IP:-127.0.0.1} -j DROP 2>/dev/null || true

# Добавить новый правило iptables для ограничения скорости
iptables -t mangle -I OUTPUT -o eth0 -p tcp --dport ${OLLAMA_PORT:-11434} -j MARK --set-mark 1
iptables -t mangle -A OUTPUT -m mark --mark 1 -p tcp -j REDIRECT --redir-ports ${SPEED_LIMIT}kbit

echo "Speed limit set to ${SPEED_LIMIT} kbit/s on ollama container using iptables"
