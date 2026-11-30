"""Chargement d'une course : garde-fous avant tout téléchargement."""
import pytest

from paddock.socle import ingest


def test_future_race_is_refused_before_any_download(monkeypatch):
    monkeypatch.setattr(ingest, "find_race", lambda year, circuit: {"session_key": 1,
                                                                    "date_end": "2999-12-06T15:00:00+00:00"})
    monkeypatch.setattr(ingest.openf1, "get", lambda *a, **k: pytest.fail("aucun téléchargement attendu"))
    with pytest.raises(ValueError, match="pas encore terminée"):
        ingest.ingest_race(None, 2999, "Yas Marina Circuit")
