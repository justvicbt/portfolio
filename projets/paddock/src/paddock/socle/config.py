"""Réglages communs à tout Paddock, lus depuis l'environnement (fichier .env facultatif à la racine)."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[3]
load_dotenv(ROOT / ".env")

DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"      # cache des réponses OpenF1, partagé par tous les modules
SQL_DIR = ROOT / "sql"

# Avant tout import de matplotlib : son cache reste dans data/, pas dans le dossier personnel.
os.environ.setdefault("MPLCONFIGDIR", str(DATA_DIR / ".matplotlib"))

DRY_COMPOUNDS = ("SOFT", "MEDIUM", "HARD")


@dataclass(frozen=True)
class FuelModel:
    """Hypothèse simple : la voiture brûle son carburant à débit constant."""
    start_kg: float = 100.0
    sec_per_kg: float = 0.03


@dataclass(frozen=True)
class CleaningRules:
    min_gap_ahead_s: float = 1.5     # en dessous : tour considéré "dans le trafic"
    outlier_ratio: float = 1.07      # > 107 % de la médiane du pilote : tour aberrant
    sc_buffer_s: float = 30.0        # prolongation des fenêtres SC / VSC (tour de relance)
    yellow_fallback_s: float = 60.0  # durée par défaut d'un jaune sans "CLEAR"


def database_url() -> str:
    url = os.getenv("DATABASE_URL", "sqlite:///data/paddock.db")
    # Rend le chemin SQLite relatif à la racine du projet, quel que soit le dossier courant.
    if url.startswith("sqlite:///") and not url.startswith("sqlite:////"):
        url = f"sqlite:///{ROOT / url.removeprefix('sqlite:///')}"
    return url


def season() -> int:
    return int(os.getenv("F1_SEASON", "2025"))


def circuits() -> list[str]:
    raw = os.getenv("F1_CIRCUITS", "Sakhir,Catalunya,Hungaroring,Monza")
    return [c.strip() for c in raw.split(",") if c.strip()]


# Carburant au départ par saison (kg). 2025 : hypothèse des projets d'origine. 2026 : estimation, car le
# règlement ne fixe plus qu'un débit d'énergie (article C5.2.3 : 3000 MJ/h, environ 70 % de la limite de 2025).
DEPART_KG = {2025: 100.0, 2026: 70.0}


def fuel_model(saison: int | None = None) -> FuelModel:
    """FUEL_START_KG, s'il est réglé, vaut pour toutes les saisons ; sinon la valeur de la saison (100 kg par défaut)."""
    start = os.getenv("FUEL_START_KG")
    return FuelModel(
        start_kg=float(start) if start else DEPART_KG.get(saison, FuelModel.start_kg),
        sec_per_kg=float(os.getenv("FUEL_SEC_PER_KG", "0.03")),
    )
