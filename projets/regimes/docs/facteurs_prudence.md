# Facteurs de prudence (règle de puissance v2, FAI-38, NP-45)

La puissance calculée sur l'entraînement a été trop optimiste. Ce tableau compare, expérience par expérience, ce qui était prévu et ce que le test a donné. **Règle v2** : un test n'est confirmatoire que si sa puissance atteint 80 % avec un **effet divisé par deux** et une **dispersion multipliée par 1,5** (`outils/puissance.puissance_prudente`).

| Expérience | Effet prévu | Effet du test | Rapport | Écart-type prévu | Écart-type du test | Rapport | Puissance sans prudence | Puissance, règle v2 |
|---|---|---|---|---|---|---|---|---|
| E36, placebo conjoint | 6,4 pt (E12) | 6,4 pt | — (mêmes données qu'E12) | 2,5 pt | 3,5 pt | ×1,4 | — (test unilatéral) | — |
| E22, Wang-Yan | 4,8 pt | 2,4 pt | ×0,50 | 1,5 pt | 2,5 pt | ×1,7 | 89 % | 19 % |
| E22, Bongaerts | −1,1 pt | −1,9 pt | — (effet proche de zéro) | 2,0 pt | 3,3 pt | ×1,6 | — | — |
| E20, deux vitesses | 18,5 pt | 5,1 pt | ×0,28 | 3,8 pt | 3,2 pt | ×0,8 | 99,8 % | 37 % |
| E44, deux vitesses à exposition égale | 12,1 pt | 0,1 pt | ×0,01 | 3,3 pt | 3,0 pt | ×0,9 | 95 % | 22 % |
| E44, Wang-Yan à exposition égale | 4,1 pt | 1,6 pt | ×0,40 | 1,5 pt | 2,5 pt | ×1,7 | 80 % | 15 % |

**Lecture**
- **Dispersion** : multipliée par 1,4 à 1,7 dans quatre cas sur six ; × 1,5 est un bon ordre de grandeur.
- **Effet** : quatre mesures utilisables, mais sur deux variantes seulement (Wang-Yan × 0,50 et × 0,40 ; deux vitesses × 0,28 et × 0,01). Diviser par deux n'est donc pas trop sévère, et reste trop doux pour la défense à deux vitesses.
- **Littérature** (citée par la revue n°5, lue par elle en résumé) : −26 % hors échantillon et −58 % après publication sur 97 prédicteurs (McLean et Pontiff 2016) ; Sharpe médian en baisse de 73 % entre backtest et réel sur 215 stratégies (Suhonen et al. 2017).
- **À ne pas faire** : recalculer la puissance avec l'effet *observé* sur le test. Ce chiffre ne dit rien de plus que le résultat lui-même.

**Mise à jour** : une ligne par expérience qui a un effet et une dispersion prévus sur l'entraînement.
