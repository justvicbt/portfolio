# Contrôle des données HI-Small

Données **simulées** (AMLworld, IBM). Page générée par `python -m seuil charger`. Les valeurs attendues viennent de projets tiers.

Valeurs conformes, sauf 1 écart(s) expliqué(s) sous le tableau.

| Mesure | Attendu | Trouvé | |
|---|---:|---:|---|
| Transactions | 5 078 345 | 5 078 345 | conforme |
| dont blanchiment | 5 177 | 5 177 | conforme |
| dont hors de toute tentative listée | 1 968 | 1 968 | conforme |
| Tentatives listées | 370 | 370 | conforme |
| Comptes actifs (banque sans zéros, numéro), toutes les lignes | 515 088 | 515 088 | conforme |
| Lignes après le 10 septembre | 1 108 | 1 108 | conforme |
| dont blanchiment, après le 10 septembre | 655 | 655 | conforme |
| Schémas différents | 8 | 8 | conforme |
| Devises | 15 | 15 | conforme |
| Transactions de tentatives hors ACH | 0 | 1 | **écart** |
| Blanchiment par Wire ou Reinvestment | 0 | 0 | conforme |
| Lignes de Patterns | 3 209 | 3 209 | conforme |
| dont rattachées à une transaction | 3 209 | 3 209 | conforme |

Écarts expliqués, la valeur attendue reste celle de départ :

- **Transactions de tentatives hors ACH :** la source annonçait 100 % d'ACH, un arrondi de 99,97 %. Une transaction sur 3 209 passe en Bitcoin (ligne 3015 de Patterns). Elle est bien dans le fichier d'origine.

## Sans valeur attendue exacte

- Tentatives coupées par la fin de la période utile : 102. Entièrement après : 7.
- Transferts d'un compte vers lui-même : 591 212, soit 11,6 % des lignes (attendu : environ 12 %).
- Banques écrites avec et sans zéros de tête, ramenées à une seule écriture : 58. Comptes que cela aurait comptés en double : 0. `010` et `0010` désignent la même banque.

## Rattachement des lignes de Patterns

Lignes non rattachées : aucune.

Lignes qui correspondent à plusieurs transactions identiques : aucune.

## Jour par jour

| Jour | Transactions | dont blanchiment |
|---|---:|---:|
| jeu 01/09 | 1 114 921 | 322 |
| ven 02/09 | 754 449 | 408 |
| sam 03/09 | 207 382 | 391 |
| dim 04/09 | 207 430 | 407 |
| lun 05/09 | 482 650 | 471 |
| mar 06/09 | 482 089 | 531 |
| mer 07/09 | 482 751 | 497 |
| jeu 08/09 | 482 773 | 539 |
| ven 09/09 | 654 467 | 514 |
| sam 10/09 | 208 325 | 442 |
| dim 11/09 | 396 | 232 |
| lun 12/09 | 281 | 170 |
| mar 13/09 | 184 | 106 |
| mer 14/09 | 121 | 70 |
| jeu 15/09 | 46 | 28 |
| ven 16/09 | 46 | 26 |
| sam 17/09 | 23 | 15 |
| dim 18/09 | 11 | 8 |

## Fichiers lus

| Fichier | Octets | SHA-256 |
|---|---:|---|
| `HI-Small_Trans.csv` | 475 664 283 | `b19d39f515523373f991b689c07e11e7b0b95c17a2c27a87d91584ae16c5b040` |
| `HI-Small_Patterns.txt` | 323 844 | `2c546b5ce6009e73851f0139af053cf845f08bf92f3bc82fe1eb937dec2ef39b` |
