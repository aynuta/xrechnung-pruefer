"""Tests für das GitHub-Action-Verhalten (API-Key-Header, reine JSON-Ausgabe)."""

import json
import os

import pytest

import xrechnung_pruefer.client as client


class _SahteYanit:
    def __init__(self, govde):
        self._govde = govde

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self._govde


@pytest.fixture
def yakalanan(monkeypatch):
    kutu = {}

    def taklit(req, timeout=None):
        kutu["headers"] = {k.lower(): v for k, v in req.header_items()}
        kutu["url"] = req.full_url
        return _SahteYanit(b'{"status": "OK"}')

    monkeypatch.setattr(client.urllib.request, "urlopen", taklit)
    return kutu


def test_api_key_header_gonderilir(yakalanan):
    sonuc = client.validate(b"<Invoice/>", api_key="test-abc-123")
    assert sonuc["status"] == "OK"
    assert yakalanan["headers"].get("x-api-key") == "test-abc-123"


def test_api_key_yoksa_baslik_eklenmez(yakalanan):
    client.validate(b"<Invoice/>")
    assert "x-api-key" not in yakalanan["headers"]


def test_cli_json_ciktisi_saf(monkeypatch, capsys):
    """--json ile stdout yalnızca JSON olmalı (CI ayrıştırması buna dayanır)."""
    from xrechnung_pruefer import cli

    bozuk = {
        "status": "FEHLER",
        "rechnung": {"nummer": "RE-1"},
        "fehler": [{"code": "BR-DE-15", "text": ""}],
        "hinweise": [],
    }
    monkeypatch.setattr(cli, "validate", lambda *a, **k: dict(bozuk))

    dosya = os.path.join(os.path.dirname(__file__), "..", "examples", "rechnung-fehlerhaft.xml")
    kod = cli.main([dosya, "--json"])
    assert kod == 1
    veri = json.loads(capsys.readouterr().out)
    assert veri[0]["status"] == "FEHLER"
    assert veri[0]["fehler"][0]["code"] == "BR-DE-15"
