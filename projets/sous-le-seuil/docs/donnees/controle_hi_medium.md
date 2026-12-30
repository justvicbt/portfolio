# Contrôle des données HI-Medium

Données **simulées** (AMLworld, IBM). Page générée par `python -m seuil tester HI-Medium`. Les valeurs attendues viennent de projets tiers.

Toutes les valeurs sont conformes.

| Mesure | Attendu | Trouvé | |
|---|---:|---:|---|
| Transactions | 31 898 238 | 31 898 238 | conforme |
| dont blanchiment | 35 230 | 35 230 | conforme |
| dont hors de toute tentative listée | 12 487 | 12 487 | conforme |
| Tentatives listées | 2 756 | 2 756 | conforme |
| Comptes actifs (banque sans zéros, numéro), toutes les lignes | 2 077 023 | 2 077 023 | conforme |
| Lignes après le 16 septembre | 6 987 | 6 987 | conforme |
| dont blanchiment, après le 16 septembre | 4 084 | 4 084 | conforme |
| Schémas différents | 8 | 8 | conforme |
| Devises | 15 | 15 | conforme |
| Lignes de Patterns | 22 743 | 22 743 | conforme |
| dont rattachées à une transaction | 22 743 | 22 743 | conforme |

## Sans valeur attendue exacte

- Tentatives coupées par la fin de la période utile : 703. Entièrement après : 35.
- Transferts d'un compte vers lui-même : 2 561 860, soit 8,0 % des lignes (attendu : environ 12 %).
- Banques écrites avec et sans zéros de tête, ramenées à une seule écriture : 61. Comptes que cela aurait comptés en double : 0. `010` et `0010` désignent la même banque.

## Rattachement des lignes de Patterns

Lignes non rattachées : aucune.

Lignes qui correspondent à plusieurs transactions identiques : aucune.

## Jour par jour

| Jour | Transactions | dont blanchiment |
|---|---:|---:|
| jeu 01/09 | 4 465 985 | 1 056 |
| ven 02/09 | 3 021 258 | 1 331 |
| sam 03/09 | 828 958 | 1 373 |
| dim 04/09 | 830 607 | 1 549 |
| lun 05/09 | 1 928 599 | 1 863 |
| mar 06/09 | 1 929 090 | 2 041 |
| mer 07/09 | 1 931 015 | 2 147 |
| jeu 08/09 | 1 930 610 | 2 154 |
| ven 09/09 | 2 621 004 | 2 199 |
| sam 10/09 | 831 874 | 2 081 |
| dim 11/09 | 830 143 | 1 966 |
| lun 12/09 | 1 930 240 | 2 179 |
| mar 13/09 | 1 928 626 | 2 275 |
| mer 14/09 | 1 930 957 | 2 263 |
| jeu 15/09 | 1 930 419 | 2 253 |
| ven 16/09 | 3 021 866 | 2 416 |
| sam 17/09 | 2 020 | 1 199 |
| dim 18/09 | 1 591 | 916 |
| lun 19/09 | 1 195 | 695 |
| mar 20/09 | 855 | 492 |
| mer 21/09 | 586 | 336 |
| jeu 22/09 | 309 | 184 |
| ven 23/09 | 134 | 84 |
| sam 24/09 | 104 | 65 |
| dim 25/09 | 102 | 59 |
| lun 26/09 | 59 | 37 |
| mar 27/09 | 25 | 14 |
| mer 28/09 | 7 | 3 |

## Fichiers lus

| Fichier | Octets | SHA-256 |
|---|---:|---|
| `HI-Medium_Trans.csv` | 3 031 783 420 | `3126afb8155e7c8815d62bc5370549a7b5ae6bf7dfe872b3cd7813e66a3d7ff5` |
| `HI-Medium_Patterns.txt` | 2 279 574 | `d612cd7ed6f7761c0e36f3b788dfbae68aa0842c77145b192c777c22daba5c9f` |
