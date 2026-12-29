import argparse
import sys

from seuil import charger, regler, schemas, tester

COMMANDES = {"charger": charger.main, "schemas": schemas.main, "regler": regler.main}

analyseur = argparse.ArgumentParser(prog="python -m seuil")
commandes = analyseur.add_subparsers(dest="commande", required=True)
for nom in COMMANDES:
    commandes.add_parser(nom)
commandes.add_parser("tester").add_argument("jeu", choices=tester.FENETRES)
arguments = analyseur.parse_args()
sys.exit(tester.main(arguments.jeu) if arguments.commande == "tester" else COMMANDES[arguments.commande]())
