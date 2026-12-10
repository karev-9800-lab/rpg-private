#!/bin/bash
Xvfb :99 -screen 0 1920x1080x24 &
sleep 1
export DISPLAY=:99
x11vnc -display :99 -forever -nopw -shared -rfbport 5900 -quiet &
websockify --web=/usr/share/novnc 6080 localhost:5900 &
python login.py
