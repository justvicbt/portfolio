"""Réserve du second test final : marché US quotidien 1926–1984 (revue critique FAI-08, NP-01, H49).

    python -m experiences.reserve_us

Télécharge les facteurs Fama-French quotidiens (Kenneth French Data Library), garde le zip tel quel dans
data/reserve/ (non versionné) avec son empreinte, et contrôle la STRUCTURE de la période réservée.
**Aucune valeur de rendement n'est lue pour 1926–1984** : seuls les dates, les cases vides et les non-nombres
sont comptés. La période réservée ne sera chargée qu'une fois, en dernier, avec le CAC 40 (E15).
"""
import hashlib
import io
import zipfile

import pandas as pd
import requests

from veille.config import RACINE

URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip"
DOSSIER = RACINE / "data" / "reserve"
RAPPORT = RACINE / "resultats" / "donnees" / "reserve_us.md"
FIN_RESERVE = pd.Timestamp("1984-12-31")


def lignes_de_donnees(texte: str) -> list[list[str]]:
    """Lignes « AAAAMMJJ,… » du CSV (les en-têtes et le copyright sont ignorés). Rien n'est converti en nombre."""
    return [l.split(",") for l in texte.splitlines() if l[:8].strip().isdigit() and len(l.split(",")) >= 5]


def controle_structure(lignes: list[list[str]], fin: pd.Timestamp = FIN_RESERVE) -> dict:
    dates = pd.to_datetime([l[0].strip() for l in lignes], format="%Y%m%d")
    garde = dates <= fin
    d = dates[garde]
    cellules = [c.strip() for l, g in zip(lignes, garde) if g for c in l[1:5]]
    vides = sum(c in ("", "-99.99", "-999") for c in cellules)
    non_nombres = sum(not c.replace(".", "", 1).replace("-", "", 1).isdigit() for c in cellules if c)
    ecarts = pd.Series(d[1:] - d[:-1]).dt.days
    return {"premiere_date": d[0].date(), "derniere_date": d[-1].date(), "jours": int(len(d)),
            "doublons": int(d.duplicated().sum()), "non_croissantes": int((ecarts <= 0).sum()),
            "samedis": int((d.dayofweek == 5).sum()), "dimanches": int((d.dayofweek == 6).sum()),
            "trous_plus_de_5_jours": int((ecarts > 5).sum()), "plus_long_trou_jours": int(ecarts.max()),
            "cellules_vides_ou_manquantes": int(vides), "cellules_non_numeriques": int(non_nombres),
            "jours_apres_1984_dans_le_fichier": int((~garde).sum())}


def main() -> None:
    r = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=120)
    r.raise_for_status()
    DOSSIER.mkdir(parents=True, exist_ok=True)
    zip_nom = f"F-F_Research_Data_Factors_daily_{pd.Timestamp.today():%Y-%m-%d}.zip"
    (DOSSIER / zip_nom).write_bytes(r.content)
    empreinte = hashlib.sha256(r.content).hexdigest()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        nom = z.namelist()[0]
        texte = z.read(nom).decode("latin-1")
    c = controle_structure(lignes_de_donnees(texte))
    lignes = "\n".join(f"| {k} | {v} |" for k, v in c.items())
    RAPPORT.write_text(f"""# Réserve du second test final : marché US 1926–1984 (structure seulement)

Produit par `python -m experiences.reserve_us` le {pd.Timestamp.today():%d/%m/%Y} (revue critique FAI-08, choix de Victor).
**Aucune statistique de rendement n'a été calculée** sur la période réservée : seuls les dates et les cellules
vides ou non numériques sont comptées. La période sera utilisée une seule fois, en dernier, avec le CAC 40 (E15, H49).

- Source : Kenneth French Data Library, facteurs Fama-French quotidiens ({URL}). Marché = Mkt-RF + RF
  (indice pondéré par capitalisation, dividendes compris, non investissable à l'époque).
- Fichier dans le zip : `{nom}` ; copie gardée dans `data/reserve/{zip_nom}` (non versionnée).
- **SHA-256 du zip : `{empreinte}`**
- La base est mise à jour par son auteur : un nouveau téléchargement aura une autre empreinte. En cas de perte,
  comparer seulement la structure de 1926–1984, jamais les valeurs avant le test final.

| Contrôle (jusqu'au 31/12/1984) | Valeur |
|---|---|
{lignes}
""", encoding="utf-8")
    print(f"SHA-256 {empreinte}")
    for k, v in c.items():
        print(f"  {k} : {v}")


if __name__ == "__main__":
    main()
