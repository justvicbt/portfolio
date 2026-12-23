# E30, préparation : étapes 1 à 3 bis (avant tout protocole)

*Sections 1 à 5 écrites le 22/12/2026, **avant** le téléchargement du fichier et avant tout calcul. Demandes de Victor du même jour. La section 6 est remplie après. **0 essai** : entraînement 1990–2007 seulement.*

## 1. Conditions d'utilisation (Kenneth French Data Library, lues le 22/12/2026)
- Le site autorise un usage « comme le ferait un universitaire » : statistiques, graphiques et figures. **Il interdit toute redistribution des données**, y compris dans un logiciel distribué. L'autorisation peut être retirée.
- **Chez nous** : le fichier reste dans `data/secteurs/` (non versionné). Le dépôt ne contient que son empreinte et des statistiques, **jamais une série de secteur**. Copyright Eugene F. Fama et Kenneth R. French.

## 2. Chargeur (`experiences/e30_secteurs.py`)
- Le fichier commence en 1926 et recouvre la réserve 1926–1984. La date est lue **comme du texte** et filtrée **avant** toute conversion d'un rendement.
- Une demande avant le 01/01/1990 est toujours refusée. Une demande après le 31/12/2007 est refusée tant que `docs/protocoles/E30_*.md` ne porte pas « Statut : validé par Victor ». *Durci le 23/12/2026 : il faut désormais que l'étape A soit passée **et** que l'étape B soit validée à part ([protocole E30](protocoles/E30_vitesse_secteurs.md)).*
- Seul le tableau pondéré par la capitalisation est lu ; −99,99 et −999 deviennent des valeurs manquantes ; les pourcentages sont divisés par 100.

## 3. Univers (règle fixée d'avance)
Tous les secteurs **sans aucune valeur manquante du 01/01/1990 au 31/12/2007**, « Other » compris. Aucun autre critère, aucun retrait après avoir vu un résultat.

## 4. Mesures
- **Force du levier** L = − corrélation( r_t ; log(variance des 20 séances suivantes / variance des 20 séances précédentes) ). Le jour t n'entre dans aucune des deux variances. **L positif : la volatilité monte après une baisse.** La fenêtre de 20 séances est celle du ciblage. Cette définition est la mienne : le dossier d'origine parlait de « ρ_lev » sans formule retrouvée.
- **Valeur du timing** V = CDaR 95 % (ciblage, 10 pb, t + 2) − CDaR 95 % (exposition constante de même moyenne), sur 1999–2007. σ* de chaque secteur = médiane de sa volatilité sur **1990–1998** : rien de 1999–2007 ne sert à le régler.

## 5. Les deux filtres (seuils écrits avant le calcul)
| Filtre | Statistique | **H67 v2 abandonnée si** |
|---|---|---|
| a) Le levier est-il stable ? | Spearman entre L(1990–1998) et L(1999–2007), sur les secteurs retenus | **< 0,5** |
| b) Annonce-t-il la valeur du timing ? | Spearman entre L(1990–1998) et V(1999–2007) | **≤ 0** (mauvais signe) |

- **Un seul des deux suffit** pour abandonner H67 v2, sans dépenser d'essai.
- **Le filtre b est faible** : sans aucun lien réel, il passe une fois sur deux. Le passer n'est pas une preuve.
- **Descriptif, sans effet sur la décision** : IC à 95 % (1 000 tirages, blocs de 60 jours communs à tous les secteurs ; ils tirent les corrélations vers zéro, car ils ajoutent du bruit) ; corrélation moyenne entre secteurs et nombre effectif, par la formule de `dependance_marches.py`.
- **Ma prédiction** : a) passe 35 % ; b) bon signe 60 % ; H67 v2 survit aux deux 25 %.

## 6. Résultats
*Calculés le 22/12/2026 (`python -m experiences.e30_secteurs preliminaire`, 10 s) ; sorties `resultats/experiences/e30_preliminaire.csv` et `e30_preliminaire_secteurs.csv` (statistiques seulement). Structure du fichier : [`secteurs_french.md`](../resultats/donnees/secteurs_french.md). Les deux corrélations ont été retrouvées par un second calcul.*

**H67 v2 est abandonnée sans essai : les deux filtres échouent.** 49 secteurs sur 49 retenus.

| Filtre | Valeur | Seuil | IC descriptif | Issue |
|---|---|---|---|---|
| a) Stabilité du levier | **0,49** | au moins 0,5 | [0,01 ; 0,51] | échoue, **de justesse** |
| b) Levier → valeur du timing | **−0,05** | plus de 0 | [−0,26 ; +0,32] | échoue |

- **Le filtre a se joue à 0,013.** Seul, il ne serait pas convaincant. Mais le filtre b suffit : sur 1999–2007, le levier de 1990–1998 n'annonce rien sur la valeur du timing.
- **Ce que cela ne montre pas** : l'absence de lien. L'IC de b est large. Cela montre qu'il n'y a pas de raison de dépenser un essai.
- **L'effet de levier existe** : L est positif dans les 49 secteurs sur 1990–1998 (moyenne 0,08), mais il varie peu d'un secteur à l'autre (écart-type 0,04).
- **Nombre effectif de secteurs : environ 2,3** (corrélation moyenne 0,43), descriptif.
- **Aucune autre définition du levier n'a été essayée** : chercher celle qui passe serait un choix après coup.
- **Prédiction** : je donnais 25 % de chances de passer les deux filtres, 35 % pour a et 60 % pour b.
- **Écart** : les seuils ont été écrits avant le téléchargement, mais pas poussés sur GitHub avant le calcul. Une correction a été faite avant le téléchargement : des frais d'entrée étaient comptés à tort au premier jour de 1999 (trouvé par un test).

## 7. Demandes de Victor pour le protocole E30, à appliquer s'il est écrit (H84 seule, H67 v2 étant abandonnée)
- **Puissance** : simuler chaque statistique avec les chocs communs aux secteurs. Le nombre effectif de secteurs reste descriptif.
- **H84 sur les secteurs** : nuls GARCH et GJR ajustés à chaque secteur, chocs aux mêmes dates, IC par grappes ; épisodes propres à un secteur séparés (creux à plus de 90 jours de tout creux du S&P 500).
- **À écrire d'avance** : ce résultat ne confirme pas H84 et ne change pas sa place au test final.
