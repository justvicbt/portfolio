# E45b — Quel intervalle pour H86 au test final ?

*Complément d'[E45](E45_intervalle_final.md), demandé par Victor le 23/12/2026 avec la décision P35. Données simulées seulement : 0 essai, 0 test. Les sections ci-dessous ont été écrites avant le calcul ; la règle, le résultat et le code sont dans le même commit.*

## Décision P35 (Victor, 23/12/2026)
- **US 1885–1984 en principal** (réserves 1885–1925 et 1926–1984 réunies), **CAC 40 (2008–2026) en secondaire**.
- H86 y est une **estimation** (règle v2 non atteinte, E48). H84 reste en tête (D15) *(ordre changé ensuite par D18 : H86 en tête)*.

## Question
Quel intervalle « à 95 % » contient vraiment l'effet moyen du timing au moins 9 fois sur 10, avec si peu d'épisodes (environ 22 aux États-Unis, 4 sur le CAC 40) ?

## Mondes (aucune réserve lue)
- **GARCH, GJR et bootstrap** de l'entraînement 1990–2007, comme E45 et comme la puissance d'E48 : S&P 500 pour les réserves américaines, DAX pour le CAC 40.
- **Effets observés** : 22 ou 4 effets tirés au hasard, avec remise, parmi les 56 d'E48. C'est le seul monde où l'effet est fort (−0,099), avec sa vraie asymétrie. Ces 56 valeurs sont déjà publiées.
- 1 000 histoires par cellule, graine 20270501. **Vraie valeur** = moyenne des histoires de la cellule.
- **Contrôle déclaré, hors choix** : GJR avec une volatilité × 1,5 (aux États-Unis, 1929–1932 est plus violent que l'entraînement).

## Intervalles comparés
Élargissement de 1 ; 1,25 ; 1,5 ; 1,75 ; 2 ; 2,5 ou 3, comme E45.
- **percentile** : épisodes rééchantillonnés (400 tirages), élargi autour de son centre ;
- **centré** : moyenne ± 1,96 × écart-type bootstrap ;
- **Student** : moyenne ± t(n − 1) × écart-type / √n. Il s'élargit seul quand les épisodes sont rares.

## Règle de choix (celle d'E45)
- Deux choix séparés, un par fenêtre. Retenu : le plus court en moyenne parmi ceux qui couvrent **au moins 90 % dans les quatre mondes**, sur la première moitié des histoires.
- Contrôle sur l'autre moitié : au moins 90 % moins deux erreurs types dans la pire cellule. Sinon, échec, sans second choix improvisé.
- **Moins de 3 épisodes : pas d'intervalle.** Les valeurs sont listées telles quelles. La part des histoires concernées est publiée.

## Prédiction
États-Unis : Student ×1, 60 %. CAC 40 : Student, facteur 1 ou 1,25, 60 %. Aucun échec : 80 %.

## Limites écrites d'avance
- Les épisodes d'un même marché sont traités comme indépendants.
- L'exposition constante de référence est connue après coup : l'intervalle porte sur une description, pas sur une stratégie.
- **CAC 40** : s'il est lu après E49, ce ne sera plus un juge indépendant de l'AEX et de l'IBEX 35, qui partagent ses crises.

## Résultat
*Calculé le 23/12/2026 (`python -m experiences.e45b_intervalle_h86`, 30 s, simulé) ; sorties `resultats/experiences/e45b_choix.csv` et `e45b_couverture.csv`.*

| Fenêtre | **Intervalle retenu** | Pire cellule, moitié « choix » | Pire cellule, moitié « contrôle » | Largeur moyenne selon le monde | Moins de 3 épisodes |
|---|---|---|---|---|---|
| **US 1885–1984** (principal) | **percentile ×1** | 90,6 % | 91,2 % | 0,08 à 0,12 | 0 % |
| **CAC 2008–2026** (secondaire) | **Student ×1** | 91,4 % | 92,2 % | 0,25 à 0,39 | 5 à 7 % (GARCH, GJR, bootstrap) |

- **Renvoi du 23/12/2026** : recalibré avec le simulateur corrigé dans [E45c](E45c_simulateur_final.md). Les chiffres ci-dessous restent ceux de l'ancien simulateur.
- **Aucun échec au contrôle.** Nom à citer dans le dépôt OSF : « intervalle à couverture simulée d'au moins 90 % », avec la famille et le facteur.
- **États-Unis** : si l'effet vaut celui d'E48 (−0,10), l'intervalle exclut zéro dans 97 % des histoires. Il tient aussi dans le monde agité (92 % et 93 %).
- **CAC 40 : presque pas d'information.** Avec 4 épisodes, l'intervalle fait 0,25 à 0,39 de large et n'exclut zéro que dans 16 % des histoires, même si l'effet vaut −0,10. Le percentile simple y serait trompeur (74 à 84 % de couverture).
- **Zéro n'est pas la barre de H86** : la décision compare l'effet aux 5es centiles des nuls. L'intervalle dit seulement la précision.
- **À noter** : dans le monde bootstrap (blocs de 250 jours du vrai S&P 500 d'avant 2008), l'effet moyen simulé vaut déjà −0,11. Ce monde garde les vrais enchaînements de jours : ce n'est pas un nul, et ce n'est pas une preuve de plus, car ces données étaient déjà vues.
- **Prédictions** : fausse pour les États-Unis (percentile ×1 au lieu de Student ×1), juste pour le CAC 40 et pour l'absence d'échec.
