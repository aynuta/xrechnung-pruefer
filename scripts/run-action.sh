#!/usr/bin/env bash
# GitHub-Action-Einstiegspunkt: prüft XRechnung/ZUGFeRD-XML gegen EN 16931.
# Exit 0 = alle Dateien gültig · 1 = Regelverstöße · 2 = Datei-/Netzwerkfehler.
set -uo pipefail

kok="${GITHUB_ACTION_PATH:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
export PYTHONPATH="$kok${PYTHONPATH:+:$PYTHONPATH}"

yollar="${INPUT_PATHS:-.}"
uc="${INPUT_ENDPOINT:-https://xrechnungprofi.de/api/validate}"
sure="${INPUT_TIMEOUT:-30}"
anahtar="${INPUT_API_KEY:-}"
ek="${INPUT_EXTRA_ARGS:-}"

read -r -a yol_listesi <<< "$yollar"
if [ "${#yol_listesi[@]}" -eq 0 ]; then
  echo "::error::Keine Pfade angegeben (Eingabe 'paths')." >&2
  exit 2
fi

cikti="$(mktemp)"
hatadosya="$(mktemp)"
trap 'rm -f "$cikti" "$hatadosya"' EXIT

argumanlar=("${yol_listesi[@]}" --endpoint "$uc" --timeout "$sure" --json)
[ -n "$anahtar" ] && argumanlar+=(--api-key "$anahtar")
# extra-args bewusst ungequotet auftrennen (mehrere Optionen erlaubt)
if [ -n "$ek" ]; then
  read -r -a ek_listesi <<< "$ek"
  argumanlar+=("${ek_listesi[@]}")
fi

python3 -m xrechnung_pruefer.cli "${argumanlar[@]}" >"$cikti" 2>"$hatadosya"
rc=$?

if [ -s "$hatadosya" ]; then
  cat "$hatadosya" >&2
fi

if [ ! -s "$cikti" ]; then
  echo "::error::Der Prüfer hat keine Ausgabe erzeugt (Exit-Code $rc)." >&2
  exit "$rc"
fi

python3 - "$cikti" <<'PY'
import json
import os
import sys

yol = sys.argv[1]
try:
    veri = json.load(open(yol, encoding="utf-8"))
except json.JSONDecodeError as exc:
    print("::error::Ausgabe ist kein gültiges JSON: %s" % exc, file=sys.stderr)
    sys.exit(2)
if not isinstance(veri, list) or not veri:
    print("::error::Keine XML-Dateien gefunden.", file=sys.stderr)
    sys.exit(2)

try:
    from xrechnung_pruefer.regeln import beschreibe
except Exception:  # pragma: no cover - nur Anzeige
    def beschreibe(kod, metin=None):
        return metin or kod

satirlar, md = [], ["| Datei | Status | Regelkennungen |", "|---|---|---|"]
gecerli = hatali = 0
for s in veri:
    yol_ad = s.get("datei", "?")
    if s.get("error"):
        hatali += 1
        satirlar.append("[HATA] %s · %s" % (yol_ad, s["error"]))
        md.append("| `%s` | Hata | %s |" % (yol_ad, s["error"]))
        continue
    ok = s.get("status") == "OK"
    gecerli += ok
    hatali += not ok
    bas = s.get("rechnung") or {}
    ek = "  ·  %s" % bas["nummer"] if bas.get("nummer") else ""
    satirlar.append("[%s] %s%s" % ("OK  " if ok else "FEHLER", yol_ad, ek))
    for e in s.get("fehler") or []:
        kod = e.get("code", "?")
        satirlar.append("        %-10s %s" % (kod, beschreibe(kod, e.get("text"))))
    kodlar = ", ".join(e.get("code", "?") for e in (s.get("fehler") or [])) or "—"
    md.append("| `%s` | %s | %s |" % (yol_ad, "OK" if ok else "FEHLER", kodlar))

print("\n".join(satirlar))
print("\n%d Datei(en) · %d gültig · %d mit Regelverstößen" % (len(veri), gecerli, hatali))

if os.environ.get("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
        f.write("### XRechnung-Prüfung (EN 16931)\n\n" + "\n".join(md) + "\n")
if os.environ.get("GITHUB_OUTPUT"):
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
        f.write("geprueft=%d\nungueltig=%d\n" % (len(veri), hatali))
PY

exit "$rc"
