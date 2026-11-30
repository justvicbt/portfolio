"""Point d'entrée : python -m paddock tableau [commande]

  preparer   copie les courses du tableau depuis la base Paddock (data/tableau/tableau.db)
  app        prépare puis lance le tableau de bord Streamlit (src/paddock/tableau/app.py), par défaut
"""
import argparse
import subprocess
import sys
from pathlib import Path

from . import etl


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m paddock tableau", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", nargs="?", default="app", choices=["preparer", "app"])
    args = parser.parse_args()
    etl.preparer()
    if args.command == "app":
        app = Path(__file__).with_name("app.py")
        sys.exit(subprocess.call([sys.executable, "-m", "streamlit", "run", str(app)]))


if __name__ == "__main__":
    main()
