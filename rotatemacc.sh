#!/bin/bash
IFACE="wlan0"          # GANTI ini jadi interface kamu: ip a buat cek
MACFILE="outmacc.txt"

[ ! -f "$MACFILE" ] && { echo "$MACFILE nggak ada. Jalankan genmacc.sh dulu."; exit 1; }

trap "echo 'Stop.'; exit 0" INT

while true; do
    MAC=$(shuf -n 1 "$MACFILE")  # ambil random dari list
    
    echo "[$(date)] Ganti $IFACE ke $MAC"
    
    sudo ip link set "$IFACE" down
    sudo ip link set "$IFACE" address "$MAC"
    sudo ip link set "$IFACE" up
    sudo dhclient "$IFACE" 2>/dev/null || sudo dhclient -r "$IFACE" && sudo dhclient "$IFACE"
    
    echo "Tunggu 1 Jam..."
    sleep 3600
done
