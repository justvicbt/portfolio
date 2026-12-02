"""Chemins et réglages de l'analyse d'undercut ; ses données viennent de la base Paddock (toute la saison)."""
from paddock.socle.config import ROOT

DOCS_DIR = ROOT / "docs" / "undercut"
SQL_DIR = ROOT / "sql" / "undercut"

SEASON = 2025
SEED = 2025
N_SIMS = 20_000

# Les quatre circuits du moteur de stratégie : analyse principale publiée (option --courses pour d'autres).
MAIN_CIRCUITS = ("Sakhir", "Catalunya", "Hungaroring", "Monza")


def get_engine(saison: int = SEASON):
    """Toutes les courses de la saison présentes dans la base Paddock, copiées en mémoire dans l'ordre du calendrier."""
    from paddock.socle.db import selection
    return selection(saison)
