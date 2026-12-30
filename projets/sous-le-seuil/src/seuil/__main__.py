import argparse
import sys

from seuil import charger, exporter, lire, regler, schemas, sous_le_seuil, tester

COMMANDES = {"schemas": schemas.main, "regler": regler.main,
             "sous-le-seuil": sous_le_seuil.main, "lire": lire.main, "exporter": exporter.main}

analyseur = argparse.ArgumentParser(prog="python -m seuil")
commandes = analyseur.add_subparsers(dest="commande", required=True)
for nom in COMMANDES:
    commandes.add_parser(nom)
commandes.add_parser("charger").add_argument("jeu", nargs="?", choices=tester.FENETRES, default="HI-Small")
commandes.add_parser("tester").add_argument("jeu", choices=tester.FENETRES)
arguments = analyseur.parse_args()
if "jeu" in arguments:
    sys.exit({"charger": charger, "tester": tester}[arguments.commande].main(arguments.jeu))
sys.exit(COMMANDES[arguments.commande]())
