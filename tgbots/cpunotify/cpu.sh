#!/bin/bash

echo `sensors | grep temp1` > /media/nextcloud/projects/cpunotify/cpu_temp
a=`cat /media/nextcloud/projects/cpunotify/cpu_temp`
b=${a//temp1: /}; b=${b//+/}; b=${b//°C/}; echo $b > /media/nextcloud/projects/cpunotify/cpu_temp
echo `rev /media/nextcloud/projects/cpunotify/cpu_temp | cut -c 18- | rev` > /media/nextcloud/projects/cpunotify/cpu_temp

