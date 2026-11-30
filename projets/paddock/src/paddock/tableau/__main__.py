"""Point d'entrée : python -m paddock tableau

Lance le tableau de bord Streamlit (src/paddock/tableau/app.py) sur la base Paddock : toutes les courses
chargées avec python -m paddock charger y sont proposées.
"""
import argparse
import subprocess
import sys
from pathlib import Path


def main() -> None:
    argparse.ArgumentParser(prog="python -m paddock tableau", description=__doc__,
                            formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    app = Path(__file__).with_name("app.py")
    sys.exit(subprocess.call([sys.executable, "-m", "streamlit", "run", str(app)]))


if __name__ == "__main__":
    main()
