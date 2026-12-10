#!/usr/bin/python3

import os

command = os.system('echo "Prrt11253#@!" | sudo -S systemctl stop wg-quick@wg1; curl ifconfig.me > ip ; echo "Prrt11253#@!" | sudo -S systemctl start wg-quick@wg1')
