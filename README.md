# CryptonEvilTwin 📡

**Sahte erişim noktası (evil twin) simülasyonu** — Crypton ailesinden.

Kali’de hedef Wi‑Fi’nin aynı SSID’li kopyasını kaldır, istemcileri deauth ile düşür, captive portal ile kimlik bilgisi yakala. NAT ile portal sonrası internet, cihaz parmak izi ve canlı istemci paneli dahildir.

![CryptonEvilTwin](assets/readme-banner.svg)

<p align="left">
  <img alt="platform" src="https://img.shields.io/badge/platform-Kali%20Linux-F59E0B?style=flat-square&labelColor=15110A" />
  <img alt="stack" src="https://img.shields.io/badge/stack-hostapd%20%2B%20dnsmasq-FBBF24?style=flat-square&labelColor=15110A" />
  <img alt="focus" src="https://img.shields.io/badge/focus-Wi%E2%80%91Fi%20evil%20twin-A8A29E?style=flat-square&labelColor=15110A" />
</p>

## Ne işe yarar?

Yetkili kablosuz güvenlik testlerinde “aynı isimli açık AP + portal” senaryosunu göstermek için.

CRYPTON Evil Twin; tarama, deauth, sahte AP, DHCP/DNS, portal şablonları ve yakalanan kayıtları tek arayüzde yönetir. CamExp ile aynı koyu tema dilini kullanır.

## Nasıl çalışır?

```
Gerçek Wi‑Fi (SSID)
        │
        ├─ deauth ──► istemci kopar
        │
        ▼
  Sahte AP (aynı SSID, açık)
        │
        ▼
  dnsmasq DHCP / DNS  →  10.0.0.1 captive portal
        │
        ▼
  Giriş bilgisi yakalanır (+ isteğe bağlı konum / fingerprint)
        │
        ▼
  NAT ile gerçek internet (portal sonrası)
```

## Özellikler

- **Ağ tarama** — monitor mod + airodump; çift tıkla SSID / BSSID / kanal doldur
- **Hedefli deauth** — tüm ağ veya tek istemci MAC
- **Sahte AP** — hostapd ile aynı SSID (açık ağ)
- **Captive portal** — generic, Starbucks, corporate, operatör / otel şablonları; SSID’ye göre otomatik seçim; özel logo URL
- **Portal önizleme** — şablonu tarayıcıda gör
- **Internet paylaşımı (NAT)** — portal sonrası gerçek net; DNS akıllı bölünür
- **Cihaz parmak izi** — User-Agent + MAC OUI → “iPhone / Samsung …”
- **Konum** — portal JS Geolocation (cihaz izin verirse)
- **Canlı istemci paneli** — bağlanan / giriş yapan, dönüşüm oranı
- **Otomatik temizlik** — Ctrl+C / çıkışta iptables, AP, monitor geri alınır

## Kurulum (Kali)

```bash
git clone https://github.com/outysles/CryptonEvilTwin.git
cd CryptonEvilTwin
sudo bash install.sh
```

Elle bağımlılık:

```bash
sudo apt update
sudo apt install aircrack-ng hostapd dnsmasq python3-tk openssl iptables -y
```

Çalıştırma (root şart — monitor / AP):

```bash
sudo python3 evil_twin_tool.py
```

Port 80 engelliyse:

```bash
sudo iptables -I INPUT -p tcp --dport 80 -j ACCEPT
```

## Kullanım

**Saldırı** sekmesi:

| Alan / kontrol | Açıklama |
|---|---|
| Kablosuz arayüz | genelde `wlan0` (`iwconfig` / `ip a`) |
| Hedef SSID / BSSID / kanal | taklit edilecek ağ |
| Hedef istemci MAC | doluysa yalnızca o cihaza deauth |
| 🔍 Ağları Tara | 12 sn tarama → tablo |
| ▶ Saldırıyı Başlat | monitor → deauth → AP → DHCP/DNS → portal |
| ⏹ Durdur | süreçleri kapat, NetworkManager’ı geri getir |
| Portal şablonu | generic · starbucks · corporate · operatör… |

Yakalanan e-posta/şifreler arayüzde listelenir; ayrıca `/tmp/evil_twin_creds.txt` dosyasına yazılır.

## İstemci tarafında ne olur?

1. Gerçek ağdan deauth ile düşer  
2. Aynı isimli (şifresiz) ağı görür, bağlanır  
3. Tarayıcı captive portal’a yönlenir  
4. Giriş bilgisi sende kaydedilir  

## Dosyalar

| Dosya | Amaç |
|---|---|
| `evil_twin_tool.py` | Ana GUI + saldırı orkestrasyonu |
| `portals.py` | Portal şablon seçimi / sunum |
| `fingerprint.py` | Cihaz parmak izi |
| `portal_*.html` | Captive portal HTML’leri |
| `install.sh` | Kali hızlı kurulum |
| `demo_portal.py` / `demo_client.py` | demo yardımcıları |

## Sık sorunlar

| Belirti | Ne bak |
|---|---|
| Monitor / tarama boş | USB Wi‑Fi passthrough; `airmon-ng check kill`; kart monitor desteklemeli |
| Portal açılmıyor | `:80` çakışması (`ss -tlnp`); istemci `10.0.0.1`’e ulaşıyor mu |
| hostapd başlamıyor | kart AP modu (`iw list`); çift arayüz desteği |
| Ağ geri gelmedi | `sudo service NetworkManager restart` |

## Not

Yalnızca kendi ağında veya izin verilen ortamlarda test et. Başkalarının kablosuz ağlarına izinsiz müdahale yasaya aykırıdır.
