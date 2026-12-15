#!/bin/bash
# =====================================================
#  Crypton EvilTwin v2.0 - Kali Linux Hizli Kurulum
#  Kullanim:  sudo bash install.sh
# =====================================================

BOLD='\033[1;32m'
NC='\033[0m'

echo -e "${BOLD}"
cat << 'EOF'
  ____ ____ ____ ____ ____ ____ ____
 ||C |||R |||Y |||P |||T |||O |||N ||
 ||__|||__|||__|||__|||__|||__|||__||
 |/__\|/__\|/__\|/__\|/__\|/__\|/__\|
     EvilTwin v2.0 - Installer
EOF
echo -e "${NC}"

if [ "$(id -u)" -ne 0 ]; then
    echo "[!] Bu betik root yetkisi ister: sudo bash install.sh"
    exit 1
fi

echo "[*] Paket listesi guncelleniyor..."
apt-get update -qq

echo "[*] Gerekli paketler kuruluyor:"
echo "    aircrack-ng hostapd dnsmasq openssl iptables python3-tk"
apt-get install -y aircrack-ng hostapd dnsmasq openssl iptables python3-tk

echo "[*] iptables kalici modul yukleniyor..."
modprobe iptable_nat 2>/dev/null || true

# Eski test dosyalarini temizle
rm -f /tmp/evil_twin_creds.txt /tmp/evil_twin_geo.txt 2>/dev/null || true

echo
echo -e "${BOLD}[âœ“] Kurulum tamamlandi!${NC}"
echo "    hostapd  : $(command -v hostapd || echo 'BULUNAMADI')"
echo "    dnsmasq  : $(command -v dnsmasq || echo 'BULUNAMADI')"
echo "    aireplay : $(command -v aireplay-ng || echo 'BULUNAMADI')"
echo "    iptables : $(command -v iptables || echo 'BULUNAMADI')"
echo
echo "[*] Crypton EvilTwin baslatiliyor..."
python3 "$(dirname "$0")/evil_twin_tool.py"
