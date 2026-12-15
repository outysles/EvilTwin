# -*- coding: utf-8 -*-
"""Demo istemcisi: kurbanin tarayicisinin yaptigi istekleri taklit eder."""
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import urllib.request
import http.client

HOST_IP = "127.0.0.1"   # Evil Twin aginda bu = 10.0.0.1
PORT = 80


def get(host, path="/"):
    conn = http.client.HTTPConnection(HOST_IP, PORT, timeout=5)
    conn.request("GET", path, headers={"Host": host})
    resp = conn.getresponse()
    body = resp.read().decode(errors="replace")
    print(f"KURBAN ISTEGI: {host}{path}")
    print(f"  Yanit: HTTP {resp.status} {resp.reason}")
    loc = resp.getheader("Location")
    if loc:
        print(f"  Adres cubuguna yazilacak adres -> {loc}")
    else:
        title = body.split("<title>")[1].split("</title>")[0] if "<title>" in body else "-"
        logo = "var" if "<svg" in body else "yok"
        print(f"  PORTAL GOSTERILIYOR (baslik: {title}, logo: {logo})")
    conn.close()
    print()


print("=== DEMO 1: Kurban google.com'a girmek istiyor ===")
get("google.com")

print("=== DEMO 2: Yonlendirme sonrasi (marka adresiyle tekrar gelir) ===")
get("wifi.turktelekom.com.tr")

print("=== DEMO 3: Kurban portalda form doldurup gonderiyor ===")
conn = http.client.HTTPConnection(HOST_IP, PORT, timeout=5)
conn.request("POST", "/login", body="email=ahmet@gmail.com&password=sifre123",
             headers={"Host": "wifi.turktelekom.com.tr",
                      "Content-Type": "application/x-www-form-urlencoded"})
resp = conn.getresponse()
print(f"POST /login -> HTTP {resp.status} (sunucu tarafinda yakalanir)")
conn.close()
