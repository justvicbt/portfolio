import argparse
import sys

from seuil import charger

COMMANDES = {"charger": charger.main}

analyseur = argparse.ArgumentParser(prog="python -m seuil")
analyseur.add_argument("commande", choices=COMMANDES)
sys.exit(COMMANDES[analyseur.parse_args().commande]())
