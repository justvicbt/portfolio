"""Paddock : python -m paddock <commande> [options]   (python -m paddock <commande> -h pour le détail)

  charger    ajoute ou remplace des courses dans la base (--saison 2025 [--courses Monza ...])
  strategie  dégradation des pneus et 1 contre 2 arrêts (moteur de stratégie)
  undercut   risque d'un undercut, Monte Carlo sur la saison
  pneus      usure des pneus sur une course, duel de deux pilotes
  carte      carte de vitesse d'un tour de qualification
  rejeu      rejoue une course avec d'autres arrêts (--saison 2025 --courses Suzuka --pilote NOR --arrets 18)
  exporter   écrit les fichiers du site : une course par fichier, l'index et la page Fiabilité
  actualiser ajoute au site les Grands Prix terminés, après contrôles (lancé par GitHub quatre fois par jour)
  tableau    tableau de bord Streamlit (rejeu des courses)
"""
import importlib
import sys

COMMANDES = {"charger": "paddock.charger", "strategie": "paddock.strategie.__main__",
             "undercut": "paddock.undercut.__main__", "pneus": "paddock.pneus.__main__",
             "carte": "paddock.carte.__main__", "tableau": "paddock.tableau.__main__",
             "rejeu": "paddock.rejeu.__main__", "exporter": "paddock.rejeu.export",
             "actualiser": "paddock.rejeu.actualiser"}


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDES:
        print(__doc__)
        sys.exit(0 if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help") else 2)
    commande = sys.argv.pop(1)
    importlib.import_module(COMMANDES[commande]).main()   # chaque commande lit ses options dans sys.argv


if __name__ == "__main__":
    main()
