<!-- Page générée par `python -m seuil lire`. Pour changer le texte, modifier src/seuil/lecture.md. -->
# Lecture du test final

> **Écrite après le test**, le 30 décembre 2026. La [page de résultats](README.md) reste telle qu'elle est sortie du calcul. Les données sont **simulées** (AMLworld, IBM).

## Les quatre verdicts et ma prédiction

Avant le test, j'avais écrit dans le [protocole](../protocole.md) : « Je m'attends à ce que C1, C2 et C4 soient remplies. C3 est la plus incertaine : le volume de dossiers peut bouger d'une banque à l'autre, même si la détection tient. »

| Condition | Ma prédiction | Mesuré | Verdict |
|---|---|---|---|
| C1, tenue | remplie | 52,1 % [49,7 ; 54,3] | **remplie** |
| C2, utilité | remplie | +23,8 points [+20,1 ; +27,6] | **remplie** |
| C3, volume | incertaine | 148,5 ; 153,8 | **remplie** |
| C4, couverture | remplie | +21,0 points [+15,4 ; +26,3] | **remplie** |

Les quatre conditions sont remplies. Je doutais de C3 à tort : le volume n'a bougé que de +1,3 % et +4,8 % par rapport à HI-Small. La section sur la réserve principale explique pourquoi c'était plus facile que je ne le croyais.

## Ce que le réglage gagne, et ce qu'il perd

C4 ne regardait que FAN-IN. Voici tous les schémas, face à Compte de passage seul au même nombre de dossiers. Ces écarts n'ont pas de verdict.

| Schéma | Tentatives | Réglage | Compte de passage seul | Différence | Écart, intervalle à 95 % |
|---|---:|---:|---:|---:|---|
| FAN-IN | 409 | 178 | 92 | +86 | +21,0 points [+15,4 ; +26,3] |
| GATHER-SCATTER | 445 | 236 | 192 | +44 | +9,9 points [+6,7 ; +13,5] |
| FAN-OUT | 390 | 105 | 97 | +8 | +2,1 points [−2,1 ; +6,6], non démontré |
| SCATTER-GATHER | 423 | 250 | 249 | +1 | +0,2 points [−2,8 ; +2,9], non démontré |
| BIPARTITE | 341 | 88 | 87 | +1 | +0,3 points [−3,5 ; +3,1], non démontré |
| STACK | 387 | 302 | 311 | −9 | −2,3 points [−4,8 ; +0,3], non démontré |
| CYCLE | 462 | 257 | 278 | −21 | −4,5 points [−7,7 ; −1,4] |
| RANDOM | 373 | 205 | 228 | −23 | −6,2 points [−9,6 ; −3,1] |

- **Gains démontrés :** FAN-IN (+86 tentatives) et GATHER-SCATTER (+44 tentatives). GATHER-SCATTER contient une collecte, c'est cohérent.
- **Pertes démontrées :** CYCLE (−21 tentatives) et RANDOM (−23 tentatives). Au même nombre de dossiers, Compte de passage seul peut descendre sous 5 000 $. Il voit alors plus de ces chaînes, où l'argent passe d'un compte à l'autre.
- **Au total,** le réglage détecte 972 réseaux au lieu de 917, soit +2,9 points [+1,3 ; +4,6]. Pour les seules tentatives complètes, l'écart est de +0,6 points [−1,4 ; +2,4], non démontré.

Couvrir FAN-IN a donc un prix, et ce prix est payé sur d'autres schémas.

## La réserve principale : c'est la même banque en plus grand

HI-Medium a chaque jour quatre fois les transactions de HI-Small, à 0,2 % près au plus.

| Jour | HI-Small | HI-Medium | Rapport |
|---|---:|---:|---:|
| jeu 01/09 | 1 114 921 | 4 465 985 | 4,006 |
| ven 02/09 | 754 449 | 3 021 258 | 4,005 |
| sam 03/09 | 207 382 | 828 958 | 3,997 |
| dim 04/09 | 207 430 | 830 607 | 4,004 |
| lun 05/09 | 482 650 | 1 928 599 | 3,996 |
| mar 06/09 | 482 089 | 1 929 090 | 4,002 |
| mer 07/09 | 482 751 | 1 931 015 | 4,000 |
| jeu 08/09 | 482 773 | 1 930 610 | 3,999 |
| ven 09/09 | 654 467 | 2 621 004 | 4,005 |
| sam 10/09 | 208 325 | 831 874 | 3,993 |

Il a aussi le même nombre de comptes exclus, 15, dans chaque fenêtre. Ce sont même les 15 mêmes numéros de compte.

Les deux jeux sont bien des tirages différents : aucune transaction n'est commune aux deux, et seulement 19 comptes sur 515 088 le sont, dont ces 15-là. Kaggle a raison de les dire indépendants. Mais ils sortent du même simulateur, avec le même rythme jour par jour et une taille multipliée par quatre.

Le test montre donc que le réglage ne tenait pas au hasard des tirages de HI-Small. Il ne montre pas qu'il tiendrait dans une banque où les clients se comportent autrement. Pour C3 en particulier, cela rendait un volume stable très probable.

La fenêtre 2 porte sur des jours que HI-Small n'a pas, mais elle suit le même rythme de semaine.

## Combien de dossiers sont utiles ?

**Calculé après le test, sans verdict.** Un dossier est utile si une transaction de blanchiment fait partie de celles qui ont déclenché l'alerte. Toutes les transactions de blanchiment comptent ici, y compris celles qui n'appartiennent à aucune tentative listée.

| | HI-Small | HI-Medium, fenêtre 1 | HI-Medium, fenêtre 2 |
|---|---:|---:|---:|
| Réglage retenu | 511 sur 5 546 (9,2 %) | 2 135 sur 22 568 (9,5 %) | 2 278 sur 23 648 (9,6 %) |
| Dispersion, 16 | 8 sur 217 (3,7 %) | 37 sur 962 (3,8 %) | 37 sur 618 (6,0 %) |
| Collecte, 8 | 213 sur 2 471 (8,6 %) | 765 sur 9 872 (7,7 %) | 879 sur 9 667 (9,1 %) |
| Compte de passage, 5 000 $ | 317 sur 2 897 (10,9 %) | 1 381 sur 11 817 (11,7 %) | 1 453 sur 13 499 (10,8 %) |

Un compte signalé par deux scénarios compte dans les deux lignes, mais une seule fois dans la première.

- Un peu moins d'un dossier sur dix est utile. Les neuf autres sont le prix de la surveillance.
- Dispersion est le moins précis des trois. C'est aussi celui qui ouvre le moins de dossiers.
- Ce sont des comptages sur tout le jeu, sans intervalle. L'écart entre les colonnes donne une idée de ce qui bouge d'un tirage à l'autre.
