# Réserve du second test final : marché US 1926–1984 (structure seulement)

Produit par `python -m experiences.reserve_us` le 19/12/2026 (revue critique FAI-08, choix de Victor).
**Aucune statistique de rendement n'a été calculée** sur la période réservée : seuls les dates et les cellules
vides ou non numériques sont comptées. La période sera utilisée une seule fois, en dernier, avec le CAC 40 (E15, H49).

- Source : Kenneth French Data Library, facteurs Fama-French quotidiens (https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip). Marché = Mkt-RF + RF
  (indice pondéré par capitalisation, dividendes compris, non investissable à l'époque).
- Fichier dans le zip : `F-F_Research_Data_Factors_daily.csv` ; copie gardée dans `data/reserve/F-F_Research_Data_Factors_daily_2026-12-19.zip` (non versionnée).
- **SHA-256 du zip : `22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa`**
- La base est mise à jour par son auteur : un nouveau téléchargement aura une autre empreinte. En cas de perte,
  comparer seulement la structure de 1926–1984, jamais les valeurs avant le test final.

| Contrôle (jusqu'au 31/12/1984) | Valeur |
|---|---|
| premiere_date | 1926-07-01 |
| derniere_date | 1984-12-31 |
| jours | 15821 |
| doublons | 0 |
| non_croissantes | 0 |
| samedis | 1158 |
| dimanches | 0 |
| trous_plus_de_5_jours | 1 |
| plus_long_trou_jours | 12 |
| cellules_vides_ou_manquantes | 0 |
| cellules_non_numeriques | 0 |
| jours_apres_1984_dans_le_fichier | 10539 |
