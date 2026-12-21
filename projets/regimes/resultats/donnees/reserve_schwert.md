# Réserve étendue du test final : marché US quotidien 1885–1925 (structure seulement)

Produit par `python -m experiences.reserve_schwert` le 21/12/2026 (NP-34, R42, décision de Victor).
**Aucune statistique de rendement n'a été calculée** : seuls les dates et les champs vides ou non numériques sont
comptés. La période sera utilisée une seule fois, dans le préenregistrement final unique, avec le CAC 40 et 1926–1984.

- **Source** : G. W. Schwert, *Indexes of United States Stock Prices from 1802 to 1987*, Journal of Business 63(3),
  1990 ; fichier STKDATD.ZIP de sa page https://www.billschwert.com/dstock.htm. Rendements quotidiens du portefeuille composite Dow Jones du 16/02/1885
  au 03/01/1928, puis du composite S&P (format annoncé : date, rendement, rendement en capital, rendement en dividendes
  estimé à partir des rendements mensuels).
- **Licence** : la page ne porte qu'une mention « © Copyright 1998-2021, G. William Schwert », sans conditions
  d'utilisation. Décision de Victor (21/12/2026) : usage privé pour la recherche, **pas de redistribution**,
  citation de Schwert (1990). Le fichier reste dans `data/reserve/schwert_stkdatd_2026-12-21.zip` (non versionné).
- Fichier(s) dans le zip : `STKDATD.DAT`.
- **SHA-256 du zip : `34841bb769160902e088b3cfe4ed34704cd1190db2811024f8f01fce03f71289`**
- Les jours après 1925 (dont 1926–1962, qui chevauchent la réserve 1926–1984) ne sont ni lus ni utilisés.

| Contrôle (jusqu'au 31/12/1925) | Valeur |
|---|---|
| premiere_date | 1885-02-17 |
| derniere_date | 1925-12-31 |
| jours | 12155 |
| doublons | 0 |
| non_croissantes | 0 |
| samedis | 1989 |
| dimanches | 0 |
| trous_plus_de_5_jours | 1 |
| plus_long_trou_jours | 135 |
| plus_long_trou_debut | 1914-07-30 |
| lignes_sans_3_champs | 0 |
| champs_non_numeriques | 0 |
| jours_apres_1925_dans_le_fichier | 10319 |
