"""Lecture du test final, écrite après lui. Relit docs/test/README.md sans jamais y toucher."""

import sys

import duckdb

from seuil import sous_le_seuil, tester
from seuil.charger import FIN_PERIODE, RACINE, nombre
from seuil.scenarios import REGLAGE
from seuil.schemas import NOMS
from seuil.sous_le_seuil import POPULATIONS, pourcent, seuil_en_texte

RESULTATS = tester.DOSSIER / "README.md"
PAGE = tester.DOSSIER / "lecture.md"
MODELE = RACINE / "src" / "seuil" / "lecture.md"
PREDICTIONS = {"C1, tenue": "remplie", "C2, utilité": "remplie", "C3, volume": "incertaine", "C4, couverture": "remplie"}


def lire_resultats(texte):
    """{première case: autres cases} pour chaque ligne de tableau de la page de résultats."""
    lignes = [[case.strip() for case in ligne.strip("|").split("|")]
              for ligne in texte.splitlines() if ligne.startswith("| ")]
    return {nom: cases for nom, *cases in lignes if nom}


def decimal(texte):
    return float(texte.replace(" ", "").replace(",", "."))


def signe(x, unite=""):
    return f"{x:+.1f}".replace(".", ",").replace("-", "−") + unite


def comparer_jeux(small, medium):
    """Transactions par jour, comptes exclus et recouvrement des deux jeux."""
    with duckdb.connect() as con:
        con.execute("SET memory_limit = '8GB'")
        con.execute(f"ATTACH '{small}' AS small (READ_ONLY)")
        con.execute(f"ATTACH '{medium}' AS medium (READ_ONLY)")
        jours = con.execute("""
            SELECT jour, a.n, b.n
            FROM (SELECT horodatage::DATE AS jour, count(*) AS n FROM small.transactions GROUP BY jour) a
            JOIN (SELECT horodatage::DATE AS jour, count(*) AS n FROM medium.transactions GROUP BY jour) b USING (jour)
            WHERE jour < $f::DATE ORDER BY jour""", {"f": FIN_PERIODE}).fetchall()
        exclus = []
        for (jeu, _), (_, (chauffe, debut, _)) in POPULATIONS.items():
            base = "small" if jeu == "HI-Small" else "medium"
            exclus.append({c for c, in con.execute(f"""
                WITH flux AS (
                    SELECT banque_de || '-' || compte_de AS de, banque_vers || '-' || compte_vers AS vers
                    FROM {base}.transactions
                    WHERE horodatage >= $c::TIMESTAMP AND horodatage < $d::TIMESTAMP
                      AND (banque_de, compte_de) <> (banque_vers, compte_vers))
                SELECT compte FROM (SELECT de AS compte, vers AS autre FROM flux UNION ALL SELECT vers, de FROM flux)
                GROUP BY compte HAVING count(DISTINCT autre) >= 100""", {"c": chauffe, "d": debut}).fetchall()})
        for base in ("small", "medium"):
            con.execute(f"CREATE TEMP TABLE comptes_{base} AS SELECT banque_de AS banque, compte_de AS compte "
                        f"FROM {base}.transactions UNION SELECT banque_vers, compte_vers FROM {base}.transactions")
        comptes, communs = con.execute(
            "SELECT (SELECT count(*) FROM comptes_small), "
            "(SELECT count(*) FROM comptes_small JOIN comptes_medium USING (banque, compte))").fetchone()
        identiques = con.execute(
            "SELECT count(*) FROM small.transactions SEMI JOIN medium.transactions USING (horodatage, banque_de, "
            "compte_de, banque_vers, compte_vers, montant_recu, devise_recue, montant_paye, devise_payee, mode)"
        ).fetchone()[0]
    return jours, exclus, comptes, communs, identiques


def rediger(resultats, releves, jours, exclus, comptes, communs, identiques):
    if not exclus[0] == exclus[1] == exclus[2]:
        raise ValueError("les comptes exclus diffèrent d'une population à l'autre : revoir le texte de la page")
    schemas = []
    for s in NOMS:
        n, vus, _, passage, ecart = resultats[s]
        schemas.append((round(decimal(vus) - decimal(passage)), s, n, vus, passage.removesuffix(",0"), ecart))
    schemas.sort(reverse=True)

    def demontres(gagnant):
        liste = [f"{s} ({'+' if d > 0 else '−'}{abs(d)} tentatives)" for d, s, *_, e in schemas
                 if "non démontré" not in e and (d > 0) == gagnant]
        return " et ".join(liste)

    volumes = [100 * (1e4 * decimal(d) / decimal(c) / tester.VOLUME_HI_SMALL - 1)
               for d, c in zip(resultats["Dossiers"], resultats["Comptes actifs"])]
    utiles = []
    for nom, cle in [("Réglage retenu", ("Réglage retenu", None))] + [
            (f"{s}, {seuil_en_texte(s, x)}", (s, x)) for s, x in REGLAGE.items() if x is not None]:
        cases = [r[cle][:2] for r in releves.values()]
        utiles.append(f"| {nom} | " + " | ".join(
            f"{nombre(u)} sur {nombre(d)} ({pourcent(u / d, 1)})" for d, u in cases) + " |")
    return MODELE.read_text(encoding="utf-8").format(
        verdicts="\n".join(f"| {c} | {p} | {resultats[c][1]} | {resultats[c][2]} |" for c, p in PREDICTIONS.items()),
        volume_1=signe(volumes[0], " %"), volume_2=signe(volumes[1], " %"),
        schemas="\n".join(f"| {s} | {n} | {vus} | {passage} | {'+' if d > 0 else '−' if d < 0 else ''}{abs(d)} | {ecart} |"
                          for d, s, n, vus, passage, ecart in schemas),
        gains=demontres(True), pertes=demontres(False),
        reseaux=resultats["Ensemble réseaux"][1], reseaux_passage=resultats["Ensemble réseaux"][3].removesuffix(",0"),
        ecart_reseaux=resultats["Ensemble réseaux"][4], ecart_completes=resultats["Complètes"][4],
        jours="\n".join(f"| {'lun mar mer jeu ven sam dim'.split()[j.weekday()]} {j:%d/%m} | {nombre(a)} | {nombre(b)} "
                        f"| {f'{b / a:.3f}'.replace('.', ',')} |" for j, a, b in jours),
        ecart_max=f"{max(abs(100 * (b / a / 4 - 1)) for _, a, b in jours):.1f}".replace(".", ","),
        exclus=len(exclus[0]), identiques="aucune" if not identiques else nombre(identiques),
        communs=communs, comptes_small=nombre(comptes), utiles="\n".join(utiles))


def main():
    absents = [f.name for f in (RESULTATS, sous_le_seuil.RELEVES, *{b for b, _ in POPULATIONS.values()}) if not f.exists()]
    if absents:
        print(f"Absent(s) : {', '.join(absents)}. Lancer d'abord tester, puis sous-le-seuil.", file=sys.stderr)
        return 2
    texte = RESULTATS.read_text(encoding="utf-8")
    resultats = lire_resultats(texte)
    # « Ensemble » sert deux fois : la première ligne est celle des réseaux.
    resultats["Ensemble réseaux"] = lire_resultats(texte.split("### Tentatives")[0])["Ensemble"]
    page = rediger(resultats, sous_le_seuil.lire_releves(), *comparer_jeux(*dict.fromkeys(b for b, _ in POPULATIONS.values())))
    PAGE.write_text(page, encoding="utf-8")
    print(f"{PAGE.relative_to(RACINE)} écrit")
    return 0
