#!/bin/sh
URL="http://192.168.4.1/img"
IMG="/mnt/us/img.png"
TMP="/tmp/download.png"
LOG="/mnt/us/wget.log"

lipc-set-prop com.lab126.powerd preventScreenSaver 1
sleep 5   # let KUAL close first

while true; do
    rm -f "$TMP"
    if wget -O "$TMP" "$URL" 2>> "$LOG" && [ -s "$TMP" ]; then
        mv "$TMP" "$IMG"
        sync
        eips -c
        eips -g "$IMG"
    else
        echo "poll failed: $(date)" >> "$LOG"
    fi
    sleep 30
done