"""Hypothèse de carburant par saison, et réglage qui s'impose à toutes."""
from paddock.socle.config import fuel_model


def test_fuel_start_depends_on_season(monkeypatch):
    monkeypatch.delenv("FUEL_START_KG", raising=False)
    assert fuel_model(2025).start_kg == 100
    assert fuel_model(2026).start_kg == 70
    assert fuel_model(2030).start_kg == 100   # saison sans estimation : la valeur historique


def test_env_overrides_every_season(monkeypatch):
    monkeypatch.setenv("FUEL_START_KG", "90")
    assert fuel_model(2025).start_kg == fuel_model(2026).start_kg == 90
