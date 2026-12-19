# Contrôle qualité des données multi-marchés

Produit par `python -m experiences.marches` (Yahoo Finance, API « chart », de 1985 à 2026-12-17). Les fichiers
eux-mêmes restent dans `data/marches/` (non versionné) ; leur provenance et leur empreinte sont dans `data/SOURCES.md`.
**Aucune statistique de performance** n'est calculée ici. Le **CAC 40 est réservé au test final** : seule sa
structure est contrôlée, aucun de ses rendements n'est affiché.

## Structure

| Marché | premiere_date | derniere_date | observations | doublons | nuls_retires | prix_non_positifs | jours_de_week_end | rendements_nuls | trous_plus_de_5_jours | plus_long_trou | aberrants_plus_de_20pct |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SPX | 1985-01-02 | 2026-12-16 | 10571 | 0 | 0 | 0 | 0 | 9 | 1 | 7 j (fin 2001-09-17) | 1 |
| DAX | 1987-12-30 | 2026-12-16 | 9855 | 0 | 168 | 0 | 0 | 0 | 10 | 6 j (fin 1990-12-27) | 0 |
| N225 | 1985-01-02 | 2026-12-17 | 10304 | 0 | 334 | 0 | 0 | 2 | 45 | 11 j (fin 2019-05-07) | 0 |
| FTSE | 1985-01-02 | 2026-12-16 | 10600 | 0 | 175 | 0 | 0 | 18 | 0 | 5 j (fin 1985-04-09) | 0 |
| CAC | 1990-03-01 | 2026-12-16 | 9347 | 0 | 147 | 0 | 0 | 16 | 1 | 6 j (fin 2012-12-27) | 0 |
| NDX | 1985-10-01 | 2026-12-16 | 10383 | 0 | 0 | 0 | 0 | 8 | 1 | 7 j (fin 2001-09-17) | 0 |
| HSI | 1986-12-31 | 2026-12-16 | 9863 | 0 | 252 | 0 | 0 | 12 | 23 | 7 j (fin 1987-10-26) | 2 |
| TSX | 1985-01-02 | 2026-12-16 | 10548 | 0 | 183 | 0 | 0 | 11 | 0 | 5 j (fin 1986-12-29) | 0 |
| SMI | 1990-11-09 | 2026-12-16 | 9067 | 0 | 162 | 0 | 0 | 10 | 16 | 6 j (fin 1991-01-03) | 0 |

## Rendements journaliers de plus de 20 % en valeur absolue (à vérifier un par un)

- **SPX** : 1987-10-19 -20.5%
- **DAX** : aucun
- **N225** : aucun
- **FTSE** : aucun
- **NDX** : aucun
- **HSI** : 1987-10-26 -33.3%, 1989-06-05 -21.7%
- **TSX** : aucun
- **SMI** : aucun

## Contrôle de la source : Nasdaq-100 Yahoo contre le NDX.csv d'E00

9826 dates communes, corrélation des rendements 1.000000, écart maximal
5.00e-07, 0 dates avec un écart de plus de 1e-6.
