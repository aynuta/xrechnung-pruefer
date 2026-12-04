"""Sık görülen EN 16931 / XRechnung kural kimlikleri için kısa açıklamalar.

Amaç: CLI çıktısında "BR-DE-15" yerine ne anlama geldiğini de göstermek.
Kaynak: EN 16931 (CEN) iş kuralları ve KoSIT XRechnung CIUS.
"""

REGELN = {
    "BR-DE-15": "Käuferreferenz / Leitweg-ID (BT-10) fehlt — bei öffentlichen Auftraggebern Pflicht.",
    "BR-DE-16": "USt-IdNr. (BT-31) oder Steuernummer (BT-32) des Verkäufers fehlt.",
    "BR-DE-17": "Die Leitweg-ID entspricht nicht dem erwarteten Format.",
    "BR-DE-1": "Der Rechnung fehlt eine Angabe, die die XRechnung vorschreibt.",
    "BR-DE-2": "Eine Pflichtangabe zum Verkäufer oder Käufer fehlt.",
    "BR-CO-13": "Steuerbetrag in der Summe passt nicht zur Summe der Positionssteuer.",
    "BR-CO-14": "Die Steuersätze in der Summe stimmen nicht mit den Positionen überein.",
    "BR-CO-15": "Zu zahlender Betrag (BT-115) ist nicht rechnerisch korrekt.",
    "BR-CO-10": "Summe der Positionen (BT-106) weicht von den Nettobeträgen ab.",
    "BR-S-05": "Kategorie S (Standardsteuersatz) mit 0 % ist unzulässig — für 0 % sind Z oder E vorgesehen.",
    "BR-S-08": "Bei Kategorie S müssen Steuersatz und Steuerbetrag konsistent sein.",
    "BR-E-10": "Bei steuerbefreiten Positionen (Kategorie E) fehlt die Begründung (BT-120).",
    "BR-Z-10": "Bei Kategorie Z (Nullsatz) ist der Steuerbetrag ungleich null.",
    "BR-AE-10": "Reverse Charge (Kategorie AE): USt-IdNr. des Leistungsempfängers (BT-48) fehlt.",
    "BR-DEX-01": "Die XML-Datei enthält kein für die XRechnung zulässiges Format (UBL oder CII erwartet).",
    "BR-01": "Die Rechnungsnummer (BT-1) fehlt.",
    "BR-02": "Das Rechnungsdatum (BT-2) fehlt oder ist kein gültiges Datum.",
    "BR-03": "Der Rechnungstyp (BT-3) fehlt oder ist ungültig.",
    "BR-04": "Die Währung (BT-5) fehlt.",
    "BR-05": "Verkäufername (BT-27) oder Anschrift fehlt.",
}


def beschreibe(code, text=None):
    """Kural kodu için kısa açıklama; sunucu metni varsa o önceliklidir."""
    if text:
        return text
    return REGELN.get(code, "Keine Kurzbeschreibung hinterlegt.")
