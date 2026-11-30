"""Chemins et réglages du tableau de bord, qui rejoue n'importe quelle course de la base Paddock."""
import os
from pathlib import Path

from paddock.socle.config import ROOT

DATA_DIR = ROOT / "data" / "tableau"

# Résultats versionnés du projet Risque d'undercut F1 (paramètres de saison estimés sur 24 courses), lus seulement.
P2_RESULTS = ROOT / "docs" / "undercut" / "results"

SEED = 2025

# Nom affiché ; un circuit absent de la liste s'affiche sous son nom OpenF1.
CIRCUIT_LABEL = {
    "Melbourne": "Australie (Melbourne)", "Shanghai": "Chine (Shanghai)", "Suzuka": "Japon (Suzuka)",
    "Sakhir": "Bahreïn (Sakhir)", "Jeddah": "Arabie saoudite (Djeddah)", "Miami": "Miami",
    "Imola": "Émilie-Romagne (Imola)", "Monte Carlo": "Monaco", "Catalunya": "Espagne (Barcelone)",
    "Montreal": "Canada (Montréal)", "Spielberg": "Autriche (Spielberg)",
    "Silverstone": "Grande-Bretagne (Silverstone)", "Spa-Francorchamps": "Belgique (Spa-Francorchamps)",
    "Hungaroring": "Hongrie (Hungaroring)", "Zandvoort": "Pays-Bas (Zandvoort)", "Monza": "Italie (Monza)",
    "Baku": "Azerbaïdjan (Bakou)", "Singapore": "Singapour", "Austin": "États-Unis (Austin)",
    "Mexico City": "Mexique (Mexico)", "Interlagos": "Brésil (Interlagos)", "Las Vegas": "Las Vegas",
    "Lusail": "Qatar (Lusail)", "Yas Marina Circuit": "Abou Dhabi (Yas Marina)", "Madring": "Espagne (Madrid)",
}

WEATHER_TOLERANCE_S = 90     # mesure la plus proche du milieu du tour, au plus à 90 s
WEATHER_MAX_GAP_S = 300      # au-delà de 5 min sans mesure, on n'interpole pas

# Seuils de suffisance des données (les deux premiers viennent du moteur de stratégie)
MIN_LAPS = 30                # tours propres par composé
MIN_STINTS = 3               # relais par composé
MIN_STINT_LAPS = 8           # tours propres pour une pente par relais
MIN_PIT_STOPS = 5            # arrêts mesurés (même seuil que la validation du simulateur d'undercut)
MAX_UNDERCUT_GAP_S = 3.0     # domaine de validation du simulateur d'undercut


def db_path() -> Path:
    """La base Paddock ; TABLEAU_DB permet d'en lire une autre (tests)."""
    from paddock.socle.db import chemin_base
    return Path(os.getenv("TABLEAU_DB") or chemin_base())


def get_engine():
    from paddock.socle.db import get_engine
    return get_engine(db_path())
