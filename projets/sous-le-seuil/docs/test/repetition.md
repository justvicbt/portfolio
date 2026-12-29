# Répétition du test sur HI-Small

Données **simulées** (AMLworld, IBM). Page générée par `python -m seuil tester`, code au commit 34122bf, avec des changements non commités. Règles : [protocole](../protocole.md).

**Ce n'est pas un résultat.** Le réglage a été choisi sur ces mêmes données. Cette page vérifie seulement que le code du test redonne les chiffres de la phase 2.

## Conditions

Intervalles à 95 %.

| | Condition | Mesuré | |
|---|---|---|---|
| C1, tenue | part de réseaux détectés : borne basse au-dessus de 43,6 % | 55,4 % [48,7 ; 62,6] | **remplie** |
| C2, utilité | écart aux comptes les plus actifs, en réseaux : borne basse au-dessus de 0 | +30,8 points [+22,6 ; +39,5] | **remplie** |
| C3, volume | dossiers pour 10 000 comptes entre 110,0 et 183,3, dans chaque fenêtre | 146,7 | **remplie** |
| C4, couverture | écart à Compte de passage seul, en tentatives FAN-IN : borne basse au-dessus de 0 | +34,3 points [+17,5 ; +53,1] | **remplie** |

## Sans verdict

Compte de passage seul ouvre le même nombre de dossiers que le réglage. Écarts en points.

### Réseaux

| | Nombre | Détectés | Part détectée | Compte de passage seul | Écart |
|---|---:|---:|---|---:|---|
| Ensemble | 195 | 108 | 55,4 % [48,7 ; 62,6] | 99,0 | +4,6 points [0,0 ; +9,2], non démontré |

### Tentatives

| | Nombre | Détectés | Part détectée | Compte de passage seul | Écart |
|---|---:|---:|---|---:|---|
| Ensemble | 308 | 158 | 51,3 % [44,5 ; 57,9] | 151,0 | +2,3 points [−1,6 ; +6,4], non démontré |
| Complètes | 206 | 119 | 57,8 % [49,4 ; 66,7] | 116,0 | +1,5 points [−3,5 ; +7,5], non démontré |
| Tronquées | 102 | 39 | 38,2 % [28,4 ; 48,3] | 35,0 | +3,9 points [−1,1 ; +9,5], non démontré |
| FAN-OUT | 38 | 8 | 21,1 % [9,7 ; 31,4] | 9,0 | −2,6 points [−12,1 ; +6,5], non démontré |
| FAN-IN | 35 | 19 | 54,3 % [38,7 ; 71,1] | 7,0 | +34,3 points [+17,5 ; +53,1] |
| SCATTER-GATHER | 43 | 28 | 65,1 % [50,0 ; 80,0] | 26,0 | +4,7 points [0,0 ; +12,5], non démontré |
| GATHER-SCATTER | 46 | 25 | 54,3 % [40,0 ; 67,4] | 24,0 | +2,2 points [0,0 ; +7,7], non démontré |
| CYCLE | 47 | 24 | 51,1 % [34,9 ; 66,0] | 25,0 | −2,1 points [−9,1 ; +5,0], non démontré |
| BIPARTITE | 29 | 8 | 27,6 % [8,7 ; 46,7] | 9,0 | −3,4 points [−20,0 ; +10,0], non démontré |
| STACK | 36 | 31 | 86,1 % [71,4 ; 97,2] | 31,0 | 0,0 points [0,0 ; 0,0], non démontré |
| RANDOM | 34 | 15 | 44,1 % [25,0 ; 65,2] | 20,0 | −14,7 points [−29,3 ; −3,3] |

### Par fenêtre

| | Fenêtre 1 |
|---|---|
| Dossiers | 5 546 |
| Dossiers par jour | 924 |
| Comptes actifs | 378 133 |
| Dossiers pour 10 000 comptes | 146,7 |
| Comptes exclus | 15 |
| Plus gros réseau (tentatives actives) | 22, vu |
| Blanchiment hors tentative vu | 145 sur 1 155 (12,6 %) |
| dont parti d'un compte exclu | 375 |

## Contre la phase 2

| | Phase 2 | Test | |
|---|---:|---:|---|
| Dossiers | 5 546 | 5 546 | identique |
| Réseaux détectés | 108 | 108 | identique |
| Tentatives complètes détectées | 119 | 119 | identique |
| Tentatives tronquées détectées | 39 | 39 | identique |
