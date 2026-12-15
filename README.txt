=====================================================
  EVIL TWIN ATTACK SIMULATOR - KULLANIM KILAVUZU
  (v2.0 - Crypton)
=====================================================

0) v2.0 YENILIKLERI
-------------------
  - Hizli kurulum: sudo bash install.sh  (aircrack-ng, hostapd,
    dnsmasq, openssl, iptables, python3-tk + baslatma)
  - Hedefli deauth: "Hedef Istemci MAC" alani doluysa sadece o
    cihaza (-c CLIENT), bos ise tum aga deauth
  - Internet paylasimi (NAT): kurban portalı gectikten sonra gercek
    internete de erisir (iptables MASQUERADE). DNS akilli bolunur:
    captive/portal domainleri sahte gateway'e, geri kalani normal
  - Cihaz parmak izi: User-Agent + MAC OUI -> "iPhone 11 iOS 17",
    "Samsung Android 14" gibi tespit (istemci tablosunda gorunur)
  - Konum takibi: portaldaki gizli JS Geolocation API ile konum
    ister, koordinatlar yakalanir ve kaydedilir (HTTPS veya izinli
    HTTP'de calisir; mobilde cihaz izin verirse)
  - Canli istemci paneli + istatistik: baglanan/giris yapan sayisi,
    donusum orani (%), en cok gorulen cihaz turu
  - Portal onizleme: "Portalı Onizle" butonu ile sablonu tarayicida
    goruntule
  - SSID'ye gore otomatik sablon (orn. Turk Telekom -> WiFigo) ve
    ozel logo URL girme
  - CamExp v2.0 ile ayni koyu tema, renkli loglar, durum cubugu
  - Otomatik temizlik (Ctrl+C / cikista iptables, AP, monitor modu)

3) CALISTIRMA (HIZLI)
---------------------
    git clone https://github.com/outysles/EvilTwin.git
    cd EvilTwin
    sudo bash install.sh



1) GENEL BILGI
---------------
Bu arac, Kali Linux uzerinde calisir. Hedef WiFi aginin ayni
isimli (SSID) sahte bir kopyasini olusturur, bagli istemcileri
"deauth" saldirisiyla koparir ve sahte aga dusurur. Istemciler
sahte oturum acma (captive portal) sayfasina giris yaptiginda
e-posta/sifre bilgileri yakalanir.

⚠ UYARI: Bu arac YALNIZCA kendi aginizda veya izin verilen
  networklerde test amacli kullanilmalidir. Baskalarinin aglarina
  izinsiz saldiri yasalara aykiri olabilir.


2) GEREKSINIMLERIN KURULUMU
----------------------------
Kali Linux'ta terminal acin ve asagidaki komutu calistirin:

    sudo apt update
    sudo apt install aircrack-ng hostapd dnsmasq python3-tk -y

Not: python3-tk, arayuz (GUI) icin gereklidir. Kali'nin tam
kurulumunda genelde hazir gelir.


3) CALISTIRMA
--------------
Aracin bulundugu klasore gidin ve sudo ile calistirin
(root yetkisi sart, yoksa monitor moduna gecemez):

    sudo python3 evil_twin_tool.py

Program acildiginda ustte YESIL renkli "CRYPTON" yazisi
ASCII sanat olarak, yazi makinesi efektiyle harf harf cikar
ve ardindan yesil tonlari arasinda yanip soner.

Guvenlik duvari port 80'i engelliyorsa portal calismayabilir;
gerekirse:

    sudo iptables -I INPUT -p tcp --dport 80 -j ACCEPT


4) ARAYUZ KULLANIMI (ADIM ADIM)
--------------------------------
SALDIRI sekmesi:

  a) Kablosuz Arayuz  -> Wi-Fi kartinizin adi (genelde "wlan0").
     Kontrol icin terminalde: iwconfig  veya  ip a
  b) Hedef SSID       -> Taklit edilecek agin adi.
  c) Hedef BSSID      -> Agin MAC adresi (bos birakilirsa
                         broadcast deauth atilir).
  d) Kanal            -> Hedef agin kanali (orn: 6).
  e) Deauth Araligi   -> Deauth paketlerinin tekrar suresi (sn).

  🔍 "Agari Tara" butonu:
     - Karti monitor moduna alir, 12 saniye airodump-ng ile tarar,
       bulunan aglari tabloya listeler.
     - Tabloda bir satira CIFT TIKLARSANIZ SSID/BSSID/Kanal
       alanlari otomatik doldurulur.

  ▶ "Saldiriyi Baslat":
     1/5 Monitor moduna gecer
     2/5 Deauth saldirisini baslatir
     3/5 hostapd ile ayni SSID'li sahte AP kurar (sifresiz/acik)
     4/5 dnsmasq ile DHCP/DNS servisini baslatir (10.0.0.x agı)
     5/5 80. portta fake portal (oturum acma sayfasi) acar

  ⏹ "Durdur":
     Tum surecleri kapatir, sanal arayuzleri siler, ag yoneticisini
     (NetworkManager) eski haline dondurur.

FAKE PORTAL SABLONLARI:
  - generic        : Genel WiFi giris sayfasi
  - starbucks_wifi : Starbucks tarzi sayfa
  - corporate      : Kurumsal ag girisi


5) YAKALANAN BILGILER
----------------------
Portalda girilen e-posta/sifreler:
  - Arayuzde "Yakalanan Bilgiler" sekmesinde listelenir.
  - Ayrica /tmp/evil_twin_creds.txt dosyasina kaydedilir.
    Goruntulemek icin: cat /tmp/evil_twin_creds.txt

"Kayitlari Temizle" butonu sadece arayuzdeki listeyi temizler.


6) ISTEMCI TARAFINDA NE OLUR?
------------------------------
1. Kullanici gercek agdan deauth ile dusurulur.
2. Ayni isimli (sifresiz) ag gorunur; cihaz baglanir.
3. Tarayici 10.0.0.1'e yonlenir (DNS tum adresleri buraya cevirir),
   fake giris sayfasi acilir.
4. Kullanici bilgilerini girer -> sizde kaydedilir.


7) SIK KARSILASILAN SORUNLAR
-----------------------------
- "Monitor moduna gecemedi" / tarama bos donuyor:
    * Sanal makinede Wi-Fi karti USB'den gecirilmeli (USB passthrough).
    * Kart monitor modunu desteklemeli (orn: Alfa kartlar idealdir).
    * once:  sudo airmon-ng check kill   (NetworkManager cakismasi)

- Portal acilmiyor / istemci sayfa goremiyor:
    * Port 80 baska bir serviste olabilir:  sudo ss -tlnp | grep :80
    * Istemcinin 10.0.0.1'e ulastigindan emin olun (dnsmasq loglari).

- hostapd baslamyor:
    * Kart AP modunu desteklemiyor olabilir:
        iw list | grep -A 10 "Supported interface modes"
    * wlan0mon uzerinden wlan0ap olusturulamadiysa kart iki ayni
      anda iki arayuz desteklemiyor olabilir.

- Arayuz gercek agina geri donmedi:
    * sudo service NetworkManager restart
    * veya yeniden baslatma:  sudo reboot


8) KLASOR ICERIGI
------------------
  evil_twin_tool.py : Ana program (Tkinter GUI)
  README.txt        : Bu kilavuz
=====================================================
