"""Cache d'OpenF1 : lu par défaut, contourné et mis à jour par sans_cache(), jamais vidé par une réponse vide."""
import json

import pytest

from paddock.socle import openf1


class Reponse:
    def __init__(self, data, status=200):
        self.data, self.status_code, self.headers, self.text = data, status, {}, ""

    def json(self):
        return self.data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(self.status_code)


@pytest.fixture
def api(monkeypatch, tmp_path):
    """OpenF1 simulé : renvoie la valeur courante de api['data'] et compte les appels."""
    etat = {"data": [{"lap": 1}], "appels": 0}

    def fake_get(url, timeout):
        etat["appels"] += 1
        return Reponse(etat["data"])

    monkeypatch.setattr(openf1, "RAW_DIR", tmp_path)
    monkeypatch.setattr(openf1, "MIN_INTERVAL_S", 0)
    monkeypatch.setattr(openf1.requests, "get", fake_get)
    monkeypatch.setattr(openf1, "modifiees", [])
    return etat


def test_cache_read_unless_refreshing(api):
    assert openf1.get("laps", session_key=1) == [{"lap": 1}]
    api["data"] = [{"lap": 2}]                      # OpenF1 corrige sa réponse
    assert openf1.get("laps", session_key=1) == [{"lap": 1}] and api["appels"] == 1
    with openf1.sans_cache():
        assert openf1.get("laps", session_key=1) == [{"lap": 2}]
    assert openf1.get("laps", session_key=1) == [{"lap": 2}] and api["appels"] == 2   # cache mis à jour
    assert len(openf1.modifiees) == 1


def test_empty_answer_never_replaces_cached_data(api, tmp_path):
    openf1.get("laps", session_key=1)
    api["data"] = []
    with openf1.sans_cache():
        assert openf1.get("laps", session_key=1) == [{"lap": 1}]
    (fichier,) = tmp_path.glob("laps_*.json")
    assert json.loads(fichier.read_text()) == [{"lap": 1}] and openf1.modifiees == []
