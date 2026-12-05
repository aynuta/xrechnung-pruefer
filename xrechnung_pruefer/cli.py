"""Komut satırı arayüzü: xrechnung-pruefer [dosya|klasör]...

Çıkış kodları: 0 = tüm faturalar geçerli · 1 = en az bir fatura kural ihlali
içeriyor · 2 = dosya/bağlantı hatası.
"""

import argparse
import json
import os
import sys
from pathlib import Path

from .client import DEFAULT_ENDPOINT, ValidationError, error_codes, is_valid, validate
from .regeln import beschreibe

XML_UZANTI = {".xml", ".cii", ".ubl"}


def dosyalar_bul(yollar):
    bulunan = []
    for y in yollar:
        p = Path(y)
        if p.is_dir():
            bulunan.extend(sorted(x for x in p.rglob("*") if x.suffix.lower() in XML_UZANTI))
        elif p.is_file():
            bulunan.append(p)
        else:
            print("UYARI: bulunamadı: %s" % y, file=sys.stderr)
    return bulunan


def insan_ciktisi(yol, sonuc):
    bas = sonuc.get("rechnung") or {}
    durum = sonuc.get("status", "?")
    isaret = "OK  " if durum == "OK" else "FEHLER"
    satir = "[%s] %s" % (isaret, yol)
    if bas.get("nummer"):
        satir += "  ·  %s" % bas["nummer"]
    if bas.get("betrag") is not None:
        satir += "  ·  %s %s" % (bas["betrag"], bas.get("waehrung") or "")
    print(satir)
    for e in sonuc.get("fehler") or []:
        kod = e.get("code", "?")
        print("        %-10s %s" % (kod, beschreibe(kod, e.get("text"))))
    for h in sonuc.get("hinweise") or []:
        print("        (Hinweis) %s" % beschreibe(h.get("code", "?"), h.get("text")))


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="xrechnung-pruefer",
        description="XRechnung/ZUGFeRD (EN 16931) XML-Dateien gegen die offiziellen Regeln prüfen.",
    )
    ap.add_argument("pfade", nargs="+", help="XML-Dateien oder Ordner")
    ap.add_argument("--json", action="store_true", help="Ergebnis als JSON ausgeben")
    ap.add_argument("--endpoint", default=DEFAULT_ENDPOINT, help="Prüf-Endpunkt (Standard: öffentliche API)")
    ap.add_argument("--timeout", type=float, default=30.0, help="Zeitlimit pro Datei in Sekunden")
    ap.add_argument(
        "--api-key",
        default=os.environ.get("XRECHNUNG_API_KEY") or None,
        help="API-Schlüssel (X-API-Key) für höhere Kontingente; Standard aus XRECHNUNG_API_KEY",
    )
    ap.add_argument("--quiet", action="store_true", help="Nur Fehler zeigen")
    a = ap.parse_args(argv)

    dosyalar = dosyalar_bul(a.pfade)
    if not dosyalar:
        print("Keine XML-Dateien gefunden.", file=sys.stderr)
        return 2

    sonuclar = []
    hata_oldu = False
    for d in dosyalar:
        try:
            s = validate(d.read_bytes(), endpoint=a.endpoint, timeout=a.timeout, api_key=a.api_key)
        except (ValidationError, ValueError, OSError) as exc:
            hata_oldu = True
            if not a.quiet:
                print("[HATA] %s · %s" % (d, exc), file=sys.stderr)
            sonuclar.append({"datei": str(d), "error": str(exc)})
            continue
        s["datei"] = str(d)
        sonuclar.append(s)
        if not a.json and (not a.quiet or not is_valid(s)):
            insan_ciktisi(d, s)

    if a.json:
        print(json.dumps(sonuclar, ensure_ascii=False, indent=2))

    gecerli = [s for s in sonuclar if s.get("status") == "OK"]
    if not a.json:
        print("\n%d Datei(en) · %d gültig · %d mit Regelverstößen" % (
            len(sonuclar), len(gecerli), len(sonuclar) - len(gecerli)))
    if hata_oldu:
        return 2
    return 0 if len(gecerli) == len(sonuclar) else 1


if __name__ == "__main__":
    raise SystemExit(main())
