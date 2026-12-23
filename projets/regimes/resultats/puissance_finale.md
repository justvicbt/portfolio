# Puissance du test final, calculée avant le préenregistrement unique (NP-35, FAI-27)

*21/12/2026 · `python -m experiences.puissance_finale` (8 s) · chiffres dans `resultats/experiences/puissance_finale.csv` · tests : `tests/test_puissance_finale.py` · **0 essai**.*

**Note du 22/12/2026 ([E45](../docs/protocoles/E45_intervalle_final.md))** : les écarts-types de H49 ci-dessous (3,3 et 3,4 points) viennent du seul monde bootstrap. Sous GARCH et GJR, ils sont de 11 à 14 points : le MDE de H49 est donc sous-estimé ici. H49 reste une estimation (D12).

**Note du 23/12/2026 ([E45c](../docs/protocoles/E45c_simulateur_final.md))** : puissance de H84 et de H86 recalculée avec le simulateur corrigé. Ce rapport n'est pas modifié.

**Aucune donnée de la réserve n'a été lue** : ni les rendements 1926–1984 (Fama-French), ni 1885–1925 (Schwert, téléchargé le 21/12/2026 mais seule sa structure est lue), ni le CAC 40. Trois entrées seulement :
- les **dates d'épisodes publiées** par Maheu, McCurdy et Song (2010, document de travail n°402 de l'université de Toronto, tableau 2, texte intégral lu le 21/12/2026). Ce sont les pics et creux mensuels du marché américain 1885–2010 selon deux algorithmes : Bry-Boschan avec les paramètres de Pagan et Sossounov (2003), et Lunde-Timmermann (2004) au seuil de 20 %. Gonzalez et al. (2005), cité par le dossier, n'est pas en accès libre (dépôt de l'ANU fermé jusqu'en 2037) ; le dépôt QUT de Pagan et Sossounov ne répond pas ;
- les **rendements du S&P 500 d'entraînement** (1990–2007), rééchantillonnés par bootstrap stationnaire (blocs de 250 jours en moyenne, 400 histoires) à la longueur de la réserve (15 821 jours pour 1926–1984, structure gelée par `reserve_us.py` ; 12 155 pour 1885–1925, structure gelée par `reserve_schwert.py` le 21/12/2026) ;
- la **loi du drawdown maximal d'un brownien** (Magdon-Ismail, Atiya, Pratap et Abu-Mostafa 2004, éq. 6 et annexe B, texte intégral lu le 21/12/2026), pour contrôler le simulateur.

## 1. Combien d'épisodes dans la réserve ?

| Datation | 1926–1984 | 1885–1925 (R42) | Ensemble |
|---|---|---|---|
| Bry-Boschan (Pagan-Sossounov) | **19** | 12 | 31 |
| Lunde-Timmermann (baisse de 20 %) | **16** | 8 | 24 |

Marchés baissiers dont le pic et le creux tombent dans la fenêtre. Liste complète dans le CSV. **Ils ne sont pas indépendants** : avec Lunde-Timmermann, 9 des 16 baisses de 1926–1984 tombent entre 1929 et 1942.

La transcription du tableau est contrôlée par les durées moyennes publiées dans le même texte (baisses : 68,2 et 66,9 semaines contre 66 publiées ; hausses : 119,4 et 159,1 contre 117,0 et 166,7, écarts dus aux dates au mois près) et par deux phrases du texte (après le creux de 1987-12, la hausse finit en 1990-06 pour Lunde-Timmermann, en 2000-03 pour Bry-Boschan). **Le contrôle par les durées est faible** : une erreur de colonne plausible (1990-06 attribué à Bry-Boschan) le passe ; seules les phrases du texte l'attrapent (test du test). Une date (1961-12) n'est imprimée qu'une fois ; l'alternance pic-creux l'impose dans les deux colonnes.

## 2. Hypothèses par épisode (H57 v2, H65)

Effet minimal détectable à 80 % de puissance, test unilatéral à 5 %, épisodes supposés indépendants :

| Épisodes | Cas | MDE Spearman (H57 v2) | MDE corrélation (H65) | R² hors échantillon correspondant |
|---|---|---|---|---|
| 16 | Lunde-Timmermann, 1926–1984 | 0,61 | 0,82 | 0,67 |
| 19 | Bry-Boschan, 1926–1984 | 0,56 | 0,76 | 0,58 |
| 24 | Lunde-Timmermann, 1885–1984 | 0,50 | 0,73 | 0,53 |
| 31 | Bry-Boschan, 1885–1984 | 0,45 | 0,68 | 0,46 |

Ces MDE sont **optimistes** :
- H57 v2 se compare au 95e centile d'un nul GARCH, plus exigeant que zéro ;
- H65 suppose une formule parfaitement calibrée ;
- les épisodes des années 1930 sont liés.

**Lecture** : le test final ne verra une loi par épisode que si elle est très forte (corrélation de rang ≥ 0,45 à 0,61). **R42 en vaut la peine** : 1885–1925 fait passer le MDE de Spearman de 0,56 à 0,45.

**Règle (1,5)** : l'effet plausible n'est pas encore connu ; il viendra d'E21 et E28 sur 1985–2026. Un test confirmatoire par épisode n'est permis que si leur estimation atteint au moins MDE / 1,5, soit **une corrélation de rang d'environ 0,37 (Bry-Boschan 1926–1984) ou 0,30 (avec 1885–1925)**. En dessous, H57 v2 et H65 deviennent des estimations au test final.

## 3. Hypothèses sur toute la période (H49, H49 étendue, H55 v2)

CDaR à 95 %, nette de 10 pb ; MDE = 2,8 écarts-types entre histoires simulées (IC à 95 %, puissance 80 %).

| Hypothèse | Fenêtre | Écart-type | MDE | Effet plausible (entraînement rééchantillonné) | Effet sur l'entraînement réel | Règle 1,5 |
|---|---|---|---|---|---|---|
| H49 : ciblage − buy & hold | 1926–1984 | 3,3 pt | **9,3 pt** | +0,8 pt | +2,0 pt | **non** : estimation |
| H49 étendue | 1885–1925 | 3,4 pt | 9,5 pt | +0,7 pt | +2,0 pt | **non** : estimation |
| H55 v2 : min(ciblage, tendance) − ciblage | 1926–1984 | 7,7 pt | **21,4 pt** | +11,4 pt | +15,7 pt | **limite** : non avec +11,4 ; oui avec +15,7 |
| H55 v2 | 1885–1925 | 7,4 pt | 20,6 pt | +10,4 pt | +15,7 pt | limite |

- **H49** : sur l'entraînement 1990–2007, le ciblage n'améliore presque pas la CDaR (−40,0 % contre −42,0 % pour le buy & hold), car la baisse lente de 2000–2002 domine. Sur les marchés déjà vus (2008–2026, krachs rapides), l'effet publié sur le drawdown maximal est de +11 à +28 points ([E04, E09](experiences/e35_recalcul.csv)), mais c'est une autre mesure et une autre période. **L'effet dépend du type de crise** ; la nature des baisses de la réserve (rapides ou lentes) n'a pas été regardée et ne doit pas l'être avant le test final.
- **H55 v2** : le filtre de tendance gagne beaucoup dans ce monde simulé, parce que les longues baisses y sont faites de blocs à dérive négative. Kaminski et Lo (2014, proposition 2) donnent une condition suffisante pour qu'une telle règle paie en rendement espéré (ρ ≥ Sharpe à la même fréquence). [NP-28](experiences/np28_autocorrelation.md) ne la trouve vérifiée sur aucun marché de l'entraînement, et ne peut pas trancher à 120 et 250 jours. Le gain de CDaR serait donc payé en rendement espéré, d'environ 1,4 à 3,1 % par an sous marche aléatoire.
- **Contrôle du simulateur** : sur des marches aléatoires gaussiennes, le drawdown maximal moyen simulé retrouve la formule de Magdon-Ismail et al. à 5 % près (test). Avec les paramètres d'entraînement (μ = 0,031 % et σ = 1,00 % par jour, en log), la formule donne 0,65 en log sur 1926–1984 ; le monde rééchantillonné donne 0,72, plus profond (grappes de volatilité). **La réserve contient le krach de 1929–1932, plus profond que tout l'entraînement** : ses écarts-types et ses effets sont probablement plus grands que ceux d'un monde construit sur 1990–2007. Ce rapport ne peut pas dire dans quel sens la règle 1,5 en serait changée.

## 4. Ce que j'en retiens (décisions à prendre par Victor avant le préenregistrement final)

1. **La phrase de P2 est trop forte.** « Une loi par épisode, testée sur un siècle de données jamais vues » suppose une puissance que la réserve n'a pas, sauf effet très fort. Proposition : « estimée sur 1985–2026, puis confrontée à 1885–1984 », avec bornes. Le test confirmatoire n'est maintenu que si E21 et E28 trouvent une corrélation de rang d'au moins 0,30 à 0,37.
2. **H49 doit être préenregistrée comme estimation** (écart de CDaR avec son IC et sa borne) plutôt que comme test, sauf si Victor juge l'effet des krachs rapides (2008–2026) plus représentatif de la réserve que celui de 1990–2007. Ce choix doit être écrit avant de lire la réserve.
3. **R42 (1885–1925) augmente nettement la puissance par épisode** : 31 épisodes au lieu de 19 avec Bry-Boschan.
4. **H55 v2 est à la limite** ; NP-28 ajoute que son gain de CDaR se paierait en rendement espéré, sauf momentum à 120–250 jours, que l'entraînement ne montre pas.

## Limites
- **Dates mensuelles** d'une version de travail (2010) ; la version publiée (JBES 2012) n'a pas été lue. La version de 2009 du même texte, qui donne des dates proches à un mois près, n'a pas été transcrite.
- **Monde simulé** construit sur 18 ans d'un seul marché ; aucune crise de type 1929.
- **MDE par écart-type entre histoires** : le test final utilisera un IC bootstrap sur une seule histoire, dont la largeur réelle peut différer (E35 : ces IC de chemin sont fragiles).
- **Longueur de 1885–1925** : 12 155 jours, dont 1 989 samedis (séances courtes) ; le simulateur les traite comme des séances complètes de l'entraînement. Première version du 21/12/2026 : 41 × 252 jours, approximation remplacée après le gel de la structure ; les conclusions n'ont pas changé.
