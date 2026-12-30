# Test final sur HI-Medium

Données **simulées** (AMLworld, IBM). Page générée par `python -m seuil tester`, code au commit 812e471. Règles : [protocole](../protocole.md).

Les résultats sont publiés tels quels, échecs compris.

## Conditions

Intervalles à 95 %.

| | Condition | Mesuré | |
|---|---|---|---|
| C1, tenue | part de réseaux détectés : borne basse au-dessus de 43,6 % | 52,1 % [49,7 ; 54,3] | **remplie** |
| C2, utilité | écart aux comptes les plus actifs, en réseaux : borne basse au-dessus de 0 | +23,8 points [+20,1 ; +27,6] | **remplie** |
| C3, volume | dossiers pour 10 000 comptes entre 110,0 et 183,3, dans chaque fenêtre | 148,5 ; 153,8 | **remplie** |
| C4, couverture | écart à Compte de passage seul, en tentatives FAN-IN : borne basse au-dessus de 0 | +21,0 points [+15,4 ; +26,3] | **remplie** |

## Sans verdict

Compte de passage seul ouvre le même nombre de dossiers que le réglage. Écarts en points.

### Réseaux

| | Nombre | Détectés | Part détectée | Compte de passage seul | Écart |
|---|---:|---:|---|---:|---|
| Ensemble | 1 866 | 972 | 52,1 % [49,7 ; 54,3] | 917,0 | +2,9 points [+1,3 ; +4,6] |
| Fenêtre 1 | 886 | 455 | 51,4 % [47,7 ; 54,6] | 435,0 | +2,3 points [+0,1 ; +4,4] |
| Fenêtre 2 | 980 | 517 | 52,8 % [49,7 ; 55,8] | 482,0 | +3,6 points [+1,5 ; +5,7] |

### Tentatives

| | Nombre | Détectés | Part détectée | Compte de passage seul | Écart |
|---|---:|---:|---|---:|---|
| Ensemble | 3 230 | 1 621 | 50,2 % [46,0 ; 53,6] | 1 534,0 | +2,7 points [+1,0 ; +4,2] |
| Complètes | 1 698 | 889 | 52,4 % [47,9 ; 56,5] | 878,0 | +0,6 points [−1,4 ; +2,4], non démontré |
| Tronquées | 1 532 | 732 | 47,8 % [42,8 ; 51,5] | 656,0 | +5,0 points [+2,9 ; +6,9] |
| FAN-OUT | 390 | 105 | 26,9 % [20,1 ; 33,6] | 97,0 | +2,1 points [−2,1 ; +6,6], non démontré |
| FAN-IN | 409 | 178 | 43,5 % [37,6 ; 48,7] | 92,0 | +21,0 points [+15,4 ; +26,3] |
| SCATTER-GATHER | 423 | 250 | 59,1 % [51,0 ; 66,7] | 249,0 | +0,2 points [−2,8 ; +2,9], non démontré |
| GATHER-SCATTER | 445 | 236 | 53,0 % [47,1 ; 58,2] | 192,0 | +9,9 points [+6,7 ; +13,5] |
| CYCLE | 462 | 257 | 55,6 % [50,2 ; 60,5] | 278,0 | −4,5 points [−7,7 ; −1,4] |
| BIPARTITE | 341 | 88 | 25,8 % [20,1 ; 31,0] | 87,0 | +0,3 points [−3,5 ; +3,1], non démontré |
| STACK | 387 | 302 | 78,0 % [72,2 ; 82,2] | 311,0 | −2,3 points [−4,8 ; +0,3], non démontré |
| RANDOM | 373 | 205 | 55,0 % [48,1 ; 60,6] | 228,0 | −6,2 points [−9,6 ; −3,1] |

### Par fenêtre

| | Fenêtre 1 | Fenêtre 2 |
|---|---|---|
| Dossiers | 22 568 | 23 648 |
| Dossiers par jour | 3 761 | 3 941 |
| Comptes actifs | 1 519 278 | 1 537 896 |
| Dossiers pour 10 000 comptes | 148,5 | 153,8 |
| Comptes exclus | 15 | 15 |
| Plus gros réseau (tentatives actives) | 87, vu | 148, vu |
| Blanchiment hors tentative vu | 560 sur 4 702 (11,9 %) | 580 sur 4 859 (11,9 %) |
| dont parti d'un compte exclu | 1 582 | 1 639 |
