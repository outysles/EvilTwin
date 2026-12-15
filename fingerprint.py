# -*- coding: utf-8 -*-
"""
Crypton Evil Twin - Cihaz Parmak İzi (Fingerprint)
User-Agent ve MAC (OUI) bilgisinden cihaz modeli / işletim sistemi tahmin eder.
Harici kütüphane gerektirmez.
"""

import re
import subprocess

# Yaygın cihaz üreticilerinin MAC OUI önekleri (ilk 3 oktet)
_OUI = {
    "Apple": ["3c:22:fb", "a8:66:7f", "f0:18:98", "dc:a9:04", "b8:53:ac",
              "04:f7:e4", "8c:85:90", "a4:5e:60", "d0:03:4b", "f4:0f:24",
              "78:7b:8a", "68:ab:1e", "2c:f0:a2", "84:fc:fe"],
    "Samsung": ["8c:77:12", "f4:09:d8", "c0:bd:d1", "50:01:bb", "b4:79:a7",
                "e4:7c:f9", "c8:19:f7", "bc:44:86", "d0:c1:b1", "a0:21:b7"],
    "Xiaomi": ["64:09:80", "28:6c:07", "f8:a4:5f", "78:11:dc", "8c:53:c3",
               "a4:da:22", "50:8f:4c", "0c:1d:c2", "9c:99:a0"],
    "Huawei": ["c4:8e:8f", "e0:24:7f", "00:e0:fc", "f4:c7:14", "78:1d:ba",
               "48:43:5a", "ac:e2:15", "74:3a:ef"],
    "Oppo": ["10:91:d1", "e8:bb:a8", "a4:5e:60", "3c:4a:92", "b0:5f:75"],
    "Vivo": ["3c:6a:0d", "f4:29:81", "c0:4a:00", "84:6a:66"],
    "OnePlus": ["c0:ee:fb", "94:65:2d", "ac:64:17", "8c:7a:3a"],
    "Google": ["3c:28:6d", "94:eb:2c", "d8:6c:63", "f4:f5:e8", "1c:fd:08"],
    "Sony": ["b0:05:94", "2c:33:7a", "fc:e9:d8", "30:39:26"],
    "LG": ["88:c9:d0", "a8:16:b2", "c4:36:6c", "70:5a:0f"],
    "Motorola": ["cc:c3:ea", "f8:e0:79", "e0:75:7d", "c0:56:e3"],
    "Nokia": ["b0:f1:ec", "94:8e:d3", "44:19:b6"],
    "Realme": ["9c:5a:44", "2c:8a:72", "30:60:23"],
    "Intel": ["3c:f0:11", "00:1b:21", "98:af:65", "a4:c4:94", "7c:70:bc"],
    "Dell": ["b8:2a:72", "f8:b1:56", "14:fe:b5", "d0:57:7b"],
    "HP": ["3c:d9:2b", "9c:b6:54", "e4:11:5b", "40:a8:f0"],
    "Lenovo": ["e4:54:e8", "c8:5b:76", "54:e1:ad", "8c:16:45"],
    "ASUS": ["2c:fd:a1", "04:d4:c4", "d0:17:c2", "38:d5:47"],
    "Acer": ["40:1c:83", "b0:83:fe", "e0:94:67"],
    "Microsoft": ["b0:83:fe", "7c:1e:52", "c8:3f:26"],
    "TP-Link": ["50:c7:bf", "b0:4e:26", "a8:57:4e", "ec:08:6b"],
    "Espressif (IoT)": ["24:0a:c4", "a4:cf:12", "68:c6:3a", "30:ae:a4"],
    "Raspberry Pi": ["b8:27:eb", "dc:a6:32", "e4:5f:01"],
    "VMware": ["00:0c:29", "00:50:56"],
    "VirtualBox": ["08:00:27"],
}

# Model kodu -> marka tahmini (Android UA'larındaki model adları)
_MODEL_HINTS = [
    ("SM-", "Samsung"), ("Galaxy", "Samsung"), ("Redmi", "Xiaomi"),
    ("Mi ", "Xiaomi"), ("POCO", "Xiaomi"), ("Pixel", "Google"),
    ("CPH", "Oppo"), ("RMX", "Realme"), ("V2", "Vivo"),
    ("ONEPLUS", "OnePlus"), ("HUAWEI", "Huawei"), ("ANA-", "Huawei"),
    ("Moto", "Motorola"), ("Nokia", "Nokia"), ("Sony", "Sony"),
]


def mac_vendor(mac):
    """MAC adresinden üretici tahmini. Bilinmiyorsa None."""
    if not mac:
        return None
    prefix = mac.lower().replace("-", ":")[:8]
    for vendor, ouis in _OUI.items():
        if prefix in ouis:
            return vendor
    return None


def get_mac(ip):
    """Komşuluk tablosundan IP'nin MAC adresini alır (best-effort)."""
    try:
        r = subprocess.run(["ip", "neigh", "show", str(ip)],
                           capture_output=True, text=True, timeout=2)
        m = re.search(r"lladdr\s+([0-9a-f:]{17})", r.stdout or "", re.I)
        return m.group(1) if m else None
    except Exception:
        return None


def fingerprint_ua(ua):
    """User-Agent'tan (cihaz_adi, tur) döndürür.
    tur: 'mobile' | 'tablet' | 'desktop' | 'unknown'"""
    if not ua:
        return ("Bilinmeyen cihaz", "unknown")
    u = ua

    # iPhone
    m = re.search(r"iPhone OS ([\d_]+)", u)
    if m:
        ver = m.group(1).replace("_", ".").split(".")[0]
        return (f"iPhone • iOS {ver}", "mobile")
    # iPad
    m = re.search(r"iPad.*OS ([\d_]+)", u)
    if m:
        ver = m.group(1).replace("_", ".").split(".")[0]
        return (f"iPad • iPadOS {ver}", "tablet")
    # Android
    if "Android" in u:
        ver = re.search(r"Android\s+([\d.]+)", u)
        ver = ver.group(1) if ver else "?"
        model = re.search(r"Android[^;]*;\s*([^;)]+?)(?:\s+Build|\))", u)
        model_name = model.group(1).strip() if model else ""
        brand = ""
        for hint, b in _MODEL_HINTS:
            if hint.lower() in model_name.lower():
                brand = b
                break
        if not brand:
            brand = model_name.split()[0] if model_name else "Android"
        label = f"{brand} • Android {ver}"
        if model_name:
            label += f" ({model_name[:18]})"
        return (label, "tablet" if "Tablet" in u else "mobile")
    # Windows
    if "Windows NT 10.0" in u:
        br = ("Edge" if "Edg/" in u else "Chrome" if "Chrome/" in u
              else "Firefox" if "Firefox/" in u else "Tarayıcı")
        return (f"Windows 10/11 PC • {br}", "desktop")
    if "Windows NT" in u:
        return ("Windows PC", "desktop")
    # macOS
    if "Macintosh" in u or "Mac OS X" in u:
        br = ("Safari" if "Safari/" in u else "Chrome" if "Chrome/" in u
              else "Firefox" if "Firefox/" in u else "Tarayıcı")
        return (f"macOS (Mac) • {br}", "desktop")
    # Linux
    if "Linux" in u:
        return ("Linux PC", "desktop")
    if "curl" in u or "python" in u.lower():
        return ("Otomatik araç", "unknown")
    return ("Bilinmeyen cihaz", "unknown")


def fingerprint(ip, ua=None):
    """IP + UA'dan tam parmak izi döndürür: {'device','kind','mac','vendor'}"""
    device, kind = fingerprint_ua(ua)
    mac = get_mac(ip)
    vendor = mac_vendor(mac)
    return {"device": device, "kind": kind, "mac": mac or "—",
            "vendor": vendor or "—"}
