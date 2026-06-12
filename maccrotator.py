#!/usr/bin/env python3

"""
MAC Address Generator & Auto-Rotator
- Generate 500 random MAC addresses ke outmacc.txt
- Ganti MAC address interface setiap 30 menit secara otomatis
- Ambil MAC dari file outmacc.txt
- Cek Interface :
		ip link show atau ifconfig -a

Usage:
  python3 maccrotator.py --generate         # Generate 100 MAC ke outmacc.txt
  python3 maccrotator.py --rotate <iface>   # Rotate MAC tiap 30 menit
  python3 maccrotator.py --all <iface>      # Generate + langsung rotate
"""

import random
import time
import subprocess
import argparse
import os
import sys
from datetime import datetime

MAC_FILE = "outmacc.txt"
INTERVAL = 30 * 60  # 30 menit dalam detik


# ─────────────────────────────────────────
# 1. GENERATE 500 MAC ADDRESS
# ─────────────────────────────────────────
def generate_mac():
    """Generate satu random MAC address dengan format xx:xx:xx:xx:xx:xx"""
    # Set bit kedua LSB byte pertama = 0 (unicast) & bit LSB = 0 (globally unique style)
    first_byte = random.randint(0x00, 0xFF) & 0xFE  # pastikan unicast
    mac = [first_byte] + [random.randint(0x00, 0xFF) for _ in range(5)]
    return ":".join(f"{b:02x}" for b in mac)


def generate_mac_list(count=500):
    """Generate sejumlah MAC address unik"""
    mac_set = set()
    while len(mac_set) < count:
        mac_set.add(generate_mac())
    return list(mac_set)


def save_mac_to_file(mac_list, filename=MAC_FILE):
    """Simpan daftar MAC ke file"""
    with open(filename, "w") as f:
        for mac in mac_list:
            f.write(mac + "\n")
    print(f"[✔] {len(mac_list)} MAC address disimpan ke '{filename}'")


# ─────────────────────────────────────────
# 2. LOAD MAC DARI FILE
# ─────────────────────────────────────────
def load_mac_from_file(filename=MAC_FILE):
    """Baca daftar MAC dari file"""
    if not os.path.exists(filename):
        print(f"[✘] File '{filename}' tidak ditemukan. Jalankan --generate dulu.")
        sys.exit(1)

    with open(filename, "r") as f:
        mac_list = [line.strip() for line in f if line.strip()]

    if not mac_list:
        print(f"[✘] File '{filename}' kosong.")
        sys.exit(1)

    print(f"[✔] Loaded {len(mac_list)} MAC address dari '{filename}'")
    return mac_list


# ─────────────────────────────────────────
# 3. GANTI MAC ADDRESS (Linux)
# ─────────────────────────────────────────
def change_mac(interface, new_mac):
    """
    Ganti MAC address interface (butuh root/sudo di Linux).
    Menggunakan ip link atau ifconfig sebagai fallback.
    """
    try:
        # Coba pakai 'ip link' (modern)
        subprocess.run(["ip", "link", "set", interface, "down"], check=True)
        subprocess.run(["ip", "link", "set", interface, "address", new_mac], check=True)
        subprocess.run(["ip", "link", "set", interface, "up"], check=True)
        return True
    except subprocess.CalledProcessError:
        pass

    try:
        # Fallback ke ifconfig
        subprocess.run(["ifconfig", interface, "down"], check=True)
        subprocess.run(["ifconfig", interface, "hw", "ether", new_mac], check=True)
        subprocess.run(["ifconfig", interface, "up"], check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"[✘] Gagal mengganti MAC: {e}")
        return False


def get_current_mac(interface):
    """Dapatkan MAC address interface saat ini"""
    try:
        result = subprocess.run(
            ["ip", "link", "show", interface],
            capture_output=True, text=True
        )
        for line in result.stdout.split("\n"):
            if "link/ether" in line:
                return line.strip().split()[1]
    except Exception:
        pass
    return "unknown"


# ─────────────────────────────────────────
# 4. AUTO-ROTATE LOOP
# ─────────────────────────────────────────
def rotate_mac_loop(interface, interval=INTERVAL):
    """Loop utama: ganti MAC tiap interval detik"""
    mac_list = load_mac_from_file()
    index = 0
    total = len(mac_list)

    print(f"\n[★] Memulai MAC rotation pada interface '{interface}'")
    print(f"[★] Interval: setiap {interval // 60} menit")
    print(f"[★] Total MAC tersedia: {total}")
    print(f"[★] Tekan Ctrl+C untuk berhenti\n")
    print("=" * 55)

    while True:
        new_mac = mac_list[index % total]
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print(f"[{timestamp}] Rotasi ke-{index + 1}")
        print(f"  Interface : {interface}")
        print(f"  MAC lama  : {get_current_mac(interface)}")

        success = change_mac(interface, new_mac)

        if success:
            print(f"  MAC baru  : {new_mac} ✔")
        else:
            print(f"  MAC baru  : GAGAL (coba jalankan sebagai root)")

        print(f"  Berikutnya: {interval // 60} menit lagi\n")

        index += 1
        time.sleep(interval)


# ─────────────────────────────────────────
# 5. MAIN
# ─────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="MAC Address Generator & Auto-Rotator",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--generate", action="store_true",
                        help="Generate 100 MAC address ke outmacc.txt")
    parser.add_argument("--rotate", metavar="INTERFACE",
                        help="Mulai rotasi MAC otomatis tiap 30 menit\n"
                             "Contoh: --rotate eth0")
    parser.add_argument("--all", metavar="INTERFACE",
                        help="Generate + langsung mulai rotasi\n"
                             "Contoh: --all eth0")
    parser.add_argument("--interval", type=int, default=60,
                        help="Interval rotasi dalam menit (default: 60)")

    args = parser.parse_args()
    interval_seconds = args.interval * 60

    if args.generate:
        mac_list = generate_mac_list(500)
        save_mac_to_file(mac_list)

    elif args.rotate:
        rotate_mac_loop(args.rotate, interval=interval_seconds)

    elif args.all:
        mac_list = generate_mac_list(500)
        save_mac_to_file(mac_list)
        rotate_mac_loop(args.all, interval=interval_seconds)

    else:
        parser.print_help()
        print("\nContoh penggunaan:")
        print("  python3 maccrotator.py --generate")
        print("  python3 maccrotator.py --rotate eth0")
        print("  python3 maccrotator.py --all wlan0 --interval 15")


if __name__ == "__main__":
    main()
