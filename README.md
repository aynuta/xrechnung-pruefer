# xrechnung-pruefer

[![ci](https://github.com/aynuta/xrechnung-pruefer/actions/workflows/ci.yml/badge.svg)](https://github.com/aynuta/xrechnung-pruefer/actions/workflows/ci.yml)
[![action-selftest](https://github.com/aynuta/xrechnung-pruefer/actions/workflows/action-selftest.yml/badge.svg)](https://github.com/aynuta/xrechnung-pruefer/actions/workflows/action-selftest.yml)
[![PyPI](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Prüft **XRechnung**- und **ZUGFeRD**-Rechnungen (EN 16931) gegen die offiziellen
Regeln und gibt die **echten Regelkennungen** zurück — `BR-DE-15`, `BR-CO-13`,
`BR-S-05`, `BR-DEX-01` … statt eines allgemeinen „ungültig".

Keine Abhängigkeiten (nur Standardbibliothek), Python 3.8+, CLI + Bibliothek.

## Installation

```bash
pip install xrechnung-pruefer
```

Oder ohne Installation im geklonten Ordner:

```bash
python -m xrechnung_pruefer.cli rechnung.xml
```

## CLI

```bash
$ xrechnung-pruefer examples/
[FEHLER] examples/rechnung-fehlerhaft.xml  ·  RE-2026-0042  ·  1841.78 EUR
        BR-DE-15   Buyer Reference / Leitweg-ID fehlt (BT-10). In der XRechnung ist dieses Feld Pflicht.
        BR-DE-16   USt-IdNr. (BT-31) oder Steuernummer (BT-32) des Verkäufers fehlt.
        BR-S-09    Steuerbetrag Block 1 ist 253.39, erwartet 301.79 (1588.39 × 19 %).
[OK  ] examples/rechnung-gueltig.xml  ·  RE-2026-0042  ·  1588.39 EUR

2 Datei(en) · 1 gültig · 1 mit Regelverstößen
```

Optionen: `--json` (maschinenlesbar), `--endpoint` (eigener Prüfdienst),
`--timeout`, `--quiet`. Exit-Codes: `0` alle gültig · `1` Regelverstöße ·
`2` Datei-/Netzwerkfehler — direkt in CI nutzbar:

```yaml
- run: xrechnung-pruefer rechnungen/ --quiet
```

## GitHub Action

Fertige Action — prüft alle XML-Rechnungen im Repo und schlägt mit Exit-Code 1 fehl,
sobald eine Rechnung eine Regel bricht. Optional mit API-Schlüssel (Secret) für
höhere Kontingente:

```yaml
name: E-Rechnungen prüfen
on: [push, pull_request]
jobs:
  xrechnung:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: aynuta/xrechnung-pruefer@v0.1.1
        with:
          paths: rechnungen/            # Datei oder Ordner, mehrere mit Leerzeichen
          # api-key: ${{ secrets.XRECHNUNG_API_KEY }}
```

Ergebnis: Schritt-Log mit Datei/Status und den Regelkennungen, Markdown-Tabelle in
der Job-Zusammenfassung, Ausgaben `geprueft` und `ungueltig`.
Die Action hat **keine Abhängigkeiten** (nutzt die Bibliothek direkt im Runner-Python).

## Bibliothek

```python
from xrechnung_pruefer import validate, is_valid, error_codes

with open("rechnung.xml", "rb") as f:
    result = validate(f.read())

if not is_valid(result):
    print(error_codes(result))          # ['BR-DE-15', 'BR-DE-16']
    for fehler in result["fehler"]:
        print(fehler["code"], fehler["text"])
print(result["rechnung"]["nummer"])     # Rechnungsnummer (BT-1)
```

## Was geprüft wird

- **EN 16931** Kerngeschäftsregeln (BR-01 … BR-CO-26)
- **Deutsche XRechnung-CIUS**: `BR-DE-1` … `BR-DE-31`, inkl. Leitweg-ID (BT-10)
- **Steuerregeln**: Kategorie/Satz-Konsistenz (`BR-S-*`, `BR-E-*`, `BR-Z-*`, `BR-AE-*`), Summen (`BR-CO-*`)
- **Formate**: UBL und CII (ZUGFeRD-XML in beiden Varianten)

## Grenzen — ehrlich

- Geprüft wird **XML**. Ein PDF ohne eingebettete XML (Scan) lässt sich nicht prüfen.
- Das ist eine **Regelprüfung**, keine Zertifizierung und keine Steuerberatung.
- Die Datei wird nicht gespeichert; die Anfrage ist zustandslos.
- Standardmäßig wird der öffentliche Prüfdienst von [xrechnungprofi.de](https://xrechnungprofi.de)
  genutzt (kostenloses Kontingent, danach kostenpflichtige Pläne). Über `--endpoint`
  bzw. das `endpoint=`-Argument lässt sich jeder kompatible Dienst verwenden — das
  Format der Antwort ist oben dokumentiert.

## Beispieldateien

`examples/rechnung-fehlerhaft.xml` löst bewusst `BR-DE-15`, `BR-DE-16` und weitere
Meldungen aus, `examples/rechnung-gueltig.xml` ist fehlerfrei — gut zum Vergleich
und für Tests.

## Tests

```bash
pip install -e ".[test]"
pytest -q                    # offline
XRECHNUNG_LIVE=1 pytest -q   # zusätzlich gegen die Live-API
```


## Fehlercode-Datensatz und Web-Widget

- **Datensatz (CC BY 4.0, DOI):** 50 EN-16931-/XRechnung-Fehlercodes mit Feldkennung als CSV/JSON —
  <https://xrechnungprofi.de/fehlercodes> · DOI [10.5281/zenodo.25427819](https://doi.org/10.5281/zenodo.25427819)
- **Online prüfen (kostenlos, ohne Anmeldung):** <https://xrechnungprofi.de/xrechnung-pruefen-online>
- **Widget für die eigene Seite** (JS, kein iframe, keine Cookies):
  `<script src="https://xrechnungprofi.de/assets/js/xr-embed.js"></script>`
  — Anleitung: <https://xrechnungprofi.de/einbetten>
- **API / OpenAPI:** <https://xrechnungprofi.de/openapi.json>

## Lizenz

MIT — siehe [LICENSE](LICENSE).
