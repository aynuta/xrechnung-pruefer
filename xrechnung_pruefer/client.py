"""HTTP istemcisi — yalnızca standart kütüphane (urllib), bağımlılık yok."""

import json
import urllib.error
import urllib.request

DEFAULT_ENDPOINT = "https://xrechnungprofi.de/api/validate"
USER_AGENT = "xrechnung-pruefer/0.1 (+https://github.com/aynuta/xrechnung-pruefer)"


class ValidationError(Exception):
    """Sunucu XML'i işleyemedi (HTTP hatası ya da JSON olmayan yanıt)."""

    def __init__(self, message, status=None, body=None):
        super().__init__(message)
        self.status = status
        self.body = body


def validate(xml, endpoint=DEFAULT_ENDPOINT, timeout=30):
    """Bir fatura XML'ini doğrular.

    Args:
        xml: XML içeriği (``str`` veya ``bytes``).
        endpoint: Doğrulama ucu; varsayılan herkese açık uç.
        timeout: Saniye cinsinden zaman aşımı.

    Returns:
        dict: ``status`` (OK/FEHLER), ``rechnung`` (başlık alanları),
        ``fehler`` (kural ihlalleri), ``hinweise``, ``anzahl``.

    Raises:
        ValidationError: HTTP 4xx/5xx veya ayrıştırılamayan yanıt.
    """
    if isinstance(xml, str):
        xml = xml.encode("utf-8")
    if not isinstance(xml, (bytes, bytearray)):
        raise TypeError("xml must be str or bytes")
    if not xml.strip():
        raise ValueError("empty XML")

    req = urllib.request.Request(
        endpoint,
        data=bytes(xml),
        method="POST",
        headers={"Content-Type": "application/xml", "User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:  # 422 ayrıştırma hatası vb.
        body = exc.read().decode("utf-8", "replace")
        raise ValidationError(
            "validation endpoint returned HTTP %s" % exc.code, status=exc.code, body=body
        ) from exc
    except urllib.error.URLError as exc:
        raise ValidationError("cannot reach validation endpoint: %s" % exc.reason) from exc

    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValidationError("endpoint returned non-JSON response", body=raw[:200]) from exc


def is_valid(result):
    """``True`` yalnızca fatura kural ihlali içermiyorsa."""
    return bool(result) and result.get("status") == "OK"


def error_codes(result):
    """Kural kimliklerini listeler, örn. ``['BR-DE-15', 'BR-DE-16']``."""
    return [e.get("code", "?") for e in (result.get("fehler") or [])]


def invoice_header(result):
    """Fatura başlığını (numara, tarih, satıcı, alıcı, tutar) döndürür."""
    return result.get("rechnung") or {}
