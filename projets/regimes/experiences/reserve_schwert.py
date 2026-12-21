"""Réserve étendue du test final : marché US quotidien 1885–1925 (Schwert 1990 ; NP-34, R42, H49 étendue).

    python -m experiences.reserve_schwert

Télécharge STKDATD.ZIP (page https://www.billschwert.com/dstock.htm), garde le zip tel quel dans data/reserve/
(non versionné : la page ne porte qu'une mention de copyright, sans conditions d'utilisation ; décision de Victor du
21/12/2026 : usage privé pour la recherche, sans redistribution, Schwert 1990 cité) et contrôle la STRUCTURE de
1885–1925. **Aucune valeur de rendement n'est lue** : seuls les dates, les champs vides et les non-nombres sont
comptés. Les jours de 1926 à 1962 du même fichier chevauchent la réserve 1926–1984 : ils ne sont ni lus ni utilisés.
Format annoncé par la page : (I8,3F10.7) — date, rendement, rendement en capital, rendement en dividendes.
"""
import hashlib
import io
import zipfile

import pandas as pd
import requests

from veille.config import RACINE

URL = "https://www.billschwert.com/stkdatd.zip"
PAGE = "https://www.billschwert.com/dstock.htm"
DOSSIER = RACINE / "data" / "reserve"
RAPPORT = RACINE / "resultats" / "donnees" / "reserve_schwert.md"
FIN_RESERVE = pd.Timestamp("1925-12-31")
CHAMPS = 3


def lignes_de_donnees(texte: str) -> list[list[str]]:
    """Lignes dont le premier champ est une date AAAAMMJJ ; rien n'est converti en nombre."""
    out = []
    for l in texte.splitlines():
        c = l.split()
        if c and len(c[0]) == 8 and c[0].isdigit():
            out.append(c)
    return out


def est_nombre(c: str) -> bool:
    return c.replace(".", "", 1).replace("-", "", 1).isdigit()


def controle_structure(lignes: list[list[str]], fin: pd.Timestamp = FIN_RESERVE) -> dict:
    dates = pd.to_datetime([l[0] for l in lignes], format="%Y%m%d")
    garde = dates <= fin
    d = dates[garde]
    gardees = [l for l, g in zip(lignes, garde) if g]
    ecarts = pd.Series(d[1:] - d[:-1]).dt.days
    trou = ecarts.idxmax() if len(ecarts) else None
    return {"premiere_date": d[0].date(), "derniere_date": d[-1].date(), "jours": int(len(d)),
            "doublons": int(d.duplicated().sum()), "non_croissantes": int((ecarts <= 0).sum()),
            "samedis": int((d.dayofweek == 5).sum()), "dimanches": int((d.dayofweek == 6).sum()),
            "trous_plus_de_5_jours": int((ecarts > 5).sum()), "plus_long_trou_jours": int(ecarts.max()),
            "plus_long_trou_debut": d[trou].date() if trou is not None else None,
            "lignes_sans_3_champs": int(sum(len(l) - 1 != CHAMPS for l in gardees)),
            "champs_non_numeriques": int(sum(not est_nombre(c) for l in gardees for c in l[1:])),
            "jours_apres_1925_dans_le_fichier": int((~garde).sum())}


def main() -> None:
    r = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=120)
    r.raise_for_status()
    DOSSIER.mkdir(parents=True, exist_ok=True)
    zip_nom = f"schwert_stkdatd_{pd.Timestamp.today():%Y-%m-%d}.zip"
    (DOSSIER / zip_nom).write_bytes(r.content)
    empreinte = hashlib.sha256(r.content).hexdigest()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        noms = z.namelist()
        texte = z.read(noms[0]).decode("latin-1")
    c = controle_structure(lignes_de_donnees(texte))
    lignes = "\n".join(f"| {k} | {v} |" for k, v in c.items())
    RAPPORT.write_text(f"""# Réserve étendue du test final : marché US quotidien 1885–1925 (structure seulement)

Produit par `python -m experiences.reserve_schwert` le {pd.Timestamp.today():%d/%m/%Y} (NP-34, R42, décision de Victor).
**Aucune statistique de rendement n'a été calculée** : seuls les dates et les champs vides ou non numériques sont
comptés. La période sera utilisée une seule fois, dans le préenregistrement final unique, avec le CAC 40 et 1926–1984.

- **Source** : G. W. Schwert, *Indexes of United States Stock Prices from 1802 to 1987*, Journal of Business 63(3),
  1990 ; fichier STKDATD.ZIP de sa page {PAGE}. Rendements quotidiens du portefeuille composite Dow Jones du 16/02/1885
  au 03/01/1928, puis du composite S&P (format annoncé : date, rendement, rendement en capital, rendement en dividendes
  estimé à partir des rendements mensuels).
- **Licence** : la page ne porte qu'une mention « © Copyright 1998-2021, G. William Schwert », sans conditions
  d'utilisation. Décision de Victor (21/12/2026) : usage privé pour la recherche, **pas de redistribution**,
  citation de Schwert (1990). Le fichier reste dans `data/reserve/{zip_nom}` (non versionné).
- Fichier(s) dans le zip : {", ".join(f"`{n}`" for n in noms)}.
- **SHA-256 du zip : `{empreinte}`**
- Les jours après 1925 (dont 1926–1962, qui chevauchent la réserve 1926–1984) ne sont ni lus ni utilisés.

| Contrôle (jusqu'au 31/12/1925) | Valeur |
|---|---|
{lignes}
""", encoding="utf-8")
    print(f"SHA-256 {empreinte} ; fichiers {noms}")
    for k, v in c.items():
        print(f"  {k} : {v}")


if __name__ == "__main__":
    main()
