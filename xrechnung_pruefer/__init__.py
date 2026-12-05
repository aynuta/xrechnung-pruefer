"""xrechnung_pruefer — XRechnung / ZUGFeRD (EN 16931) doğrulama istemcisi.

Neden bu paket: Almanya'da e-fatura zorunluluğu geldiğinden beri geliştiriciler
"bu XML geçerli mi?" sorusunu kod içinden sormak zorunda. Bu istemci tek bir
POST ile kural ihlallerini (BR-DE-15, BR-CO-13, BR-S-05 ...) resmî kural
kimlikleriyle döndürür; harici bağımlılığı yoktur (yalnızca standart kütüphane).

Kullanım:
    from xrechnung_pruefer import validate, is_valid, error_codes

    with open("rechnung.xml", "rb") as f:
        result = validate(f.read())
    if not is_valid(result):
        print(error_codes(result))
"""

from .client import (
    DEFAULT_ENDPOINT,
    ValidationError,
    error_codes,
    is_valid,
    validate,
)

__all__ = [
    "DEFAULT_ENDPOINT",
    "ValidationError",
    "error_codes",
    "is_valid",
    "validate",
]
__version__ = "0.1.1"
