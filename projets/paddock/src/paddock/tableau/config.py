"""Chemins et réglages du tableau de bord ; ses courses sont copiées depuis la base Paddock dans DEFAULT_DB."""
import os
from pathlib import Path

from paddock.socle.config import ROOT

DATA_DIR = ROOT / "data" / "tableau"
DEFAULT_DB = DATA_DIR / "tableau.db"   # copie des courses affichées ; TABLEAU_DB permet d'en lire une autre (tests)

# Résultats versionnés du projet Risque d'undercut F1 (paramètres de saison estimés sur 24 courses), lus seulement.
P2_RESULTS = ROOT / "docs" / "undercut" / "results"

SEASON = 2025
SEED = 2025


def circuits() -> list[str]:
    raw = os.getenv("TABLEAU_CIRCUITS", "Sakhir,Hungaroring,Monza,Silverstone")
    return [c.strip() for c in raw.split(",") if c.strip()]


CIRCUIT_LABEL = {"Sakhir": "Bahreïn (Sakhir)", "Hungaroring": "Hongrie (Hungaroring)",
                 "Monza": "Italie (Monza)", "Silverstone": "Grande-Bretagne (Silverstone)"}

WEATHER_TOLERANCE_S = 90     # mesure la plus proche du milieu du tour, au plus à 90 s
WEATHER_MAX_GAP_S = 300      # au-delà de 5 min sans mesure, on n'interpole pas

# Seuils de suffisance des données (les deux premiers viennent du moteur de stratégie)
MIN_LAPS = 30                # tours propres par composé
MIN_STINTS = 3               # relais par composé
MIN_STINT_LAPS = 8           # tours propres pour une pente par relais
MIN_PIT_STOPS = 5            # arrêts mesurés (même seuil que la validation du simulateur d'undercut)
MAX_UNDERCUT_GAP_S = 3.0     # domaine de validation du simulateur d'undercut


def db_path() -> Path:
    return Path(os.getenv("TABLEAU_DB", DEFAULT_DB))


def get_engine():
    from paddock.socle.db import get_engine
    return get_engine(db_path())
