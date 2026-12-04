"""Tests laufen offline; ein Live-Test nur mit XRECHNUNG_LIVE=1."""

import os

import pytest

from xrechnung_pruefer import is_valid, error_codes
from xrechnung_pruefer.client import ValidationError, validate
from xrechnung_pruefer.regeln import beschreibe


def test_is_valid_true_only_for_ok():
    assert is_valid({"status": "OK"}) is True
    assert is_valid({"status": "FEHLER"}) is False
    assert is_valid({}) is False
    assert is_valid(None) is False


def test_error_codes_extracts_rule_ids():
    result = {"fehler": [{"code": "BR-DE-15"}, {"code": "BR-DE-16"}]}
    assert error_codes(result) == ["BR-DE-15", "BR-DE-16"]
    assert error_codes({}) == []


def test_regeln_beschreibung():
    assert "Leitweg" in beschreibe("BR-DE-15")
    assert beschreibe("BR-DE-15", "server text") == "server text"
    assert beschreibe("XX-999") != ""


def test_validate_rejects_empty_input():
    with pytest.raises(ValueError):
        validate(b"   ")


def test_validate_rejects_wrong_type():
    with pytest.raises(TypeError):
        validate(123)


@pytest.mark.skipif(os.environ.get("XRECHNUNG_LIVE") != "1", reason="set XRECHNUNG_LIVE=1 to run against the live API")
def test_live_roundtrip():
    xml = b"""<?xml version="1.0" encoding="UTF-8"?><Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"></Invoice>"""
    result = validate(xml)
    assert result.get("status") in {"OK", "FEHLER"}
