#!/usr/bin/python3

import os

command = os.system('sensors | grep temp1')
command = str(command)
print(command)
f = open('cpu_temp', 'w')
f.write(command)
print('Я записал в файл')

