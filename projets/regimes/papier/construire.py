"""Reconstruit le papier : figures (depuis les CSV de résultats), puis les deux PDF (Tectonic).

    python -m papier.construire

À lancer après chaque expérience consignée au journal, une fois le texte des deux versions mis à jour.
"""
import shutil
import subprocess
import sys
from pathlib import Path

from papier import figures

DOSSIER = Path(__file__).resolve().parent
SOURCES = (DOSSIER / "fr" / "regimes_fr.tex", DOSSIER / "en" / "regimes_en.tex")


def main() -> None:
    if shutil.which("tectonic") is None:
        sys.exit("Tectonic absent : brew install tectonic")
    for tex in SOURCES:                # sous XeTeX, « » bruts s'affichent mal : utiliser \og … \fg{}
        if any(c in tex.read_text() for c in "«»"):
            sys.exit(f"{tex.name} contient des guillemets « » bruts : les remplacer par \\og … \\fg{{}}")
    figures.main()
    for k, tex in enumerate(SOURCES, 1):
        r = subprocess.run(["tectonic", "--keep-logs", tex.name], cwd=tex.parent, capture_output=True, text=True)
        erreurs = [l for l in (r.stdout + r.stderr).splitlines() if "error" in l.lower()]
        log = tex.with_suffix(".log")
        texte_log = log.read_text(errors="ignore") if log.exists() else ""
        debords = [l.strip() for l in texte_log.splitlines()                    # tables ou lignes hors de la page
                   if l.startswith("Overfull \\hbox") and float(l.split("(")[1].split("pt")[0]) > 1.0]
        log.unlink(missing_ok=True)
        for d in debords:
            print(f"  ATTENTION {tex.name} : {d}", flush=True)
        if r.returncode or erreurs:
            sys.exit(f"Échec de compilation de {tex.name} :\n" + "\n".join(erreurs))
        print(f"{k}/{len(SOURCES)} {tex.with_suffix('.pdf').relative_to(DOSSIER)} compilé", flush=True)


if __name__ == "__main__":
    main()
