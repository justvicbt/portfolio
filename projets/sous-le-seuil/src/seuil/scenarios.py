"""Les quatre scénarios et leurs crans. Aucune étiquette n'est lue ici."""

from seuil.charger import FIN_PERIODE, RACINE

DEBUT_MESURE = "2022-09-05"

# Du plus permissif au plus strict. Valeurs rondes, espacées pour que le nombre de dossiers baisse
# régulièrement sur HI-Small. Compte de passage a été resserré après une première lecture des résultats.
CRANS = {
    "Montant élevé": [10_000, 50_000, 100_000, 500_000, 1_000_000, 2_000_000,
                      5_000_000, 10_000_000, 20_000_000, 50_000_000, 100_000_000, 500_000_000],
    "Dispersion": [3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 20],
    "Collecte": [3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 40, 60],
    "Compte de passage": [100, 1_000, 2_000, 5_000, 10_000, 15_000,
                          20_000, 30_000, 50_000, 100_000, 200_000, 500_000],
}
SCENARIOS = list(CRANS)

# Réglage retenu par Victor le 30 décembre 2026, pour 1 000 dossiers par jour. Figé.
REGLAGE = {"Montant élevé": None, "Dispersion": 16, "Collecte": 8, "Compte de passage": 5_000}


def calculer(con, debut=DEBUT_MESURE, fin=FIN_PERIODE):
    """Crée flux, exclus, alertes, participations et scores (une ligne par compte et par scénario)."""
    con.execute("SET VARIABLE debut_mesure = $d", {"d": debut})
    con.execute("SET VARIABLE fin_mesure = $f", {"f": fin})
    for fichier in ("taux.sql", "scenarios.sql"):
        con.execute((RACINE / "sql" / fichier).read_text(encoding="utf-8"))
    con.execute("CREATE TEMP TABLE scores AS "
                "SELECT scenario, compte, max(valeur) AS valeur FROM alertes GROUP BY ALL")


def cran(scenario, colonne="valeur"):
    """SQL : nombre de crans franchis, de 0 (aucun) à 12 (le plus strict)."""
    return f"len(list_filter({CRANS[scenario]}, lambda seuil: coalesce({colonne}, 0) >= seuil))"
