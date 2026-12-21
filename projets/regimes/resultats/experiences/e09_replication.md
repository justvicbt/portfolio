# E09 — Les conclusions du Nasdaq-100 tiennent-elles ailleurs ?

Code : [`experiences/e09_replication.py`](../../experiences/e09_replication.py) · Tests : [`tests/test_e09_replication.py`](../../tests/test_e09_replication.py) · Données brutes : [`e09_metriques.csv`](e09_metriques.csv), [`e09_ecarts.csv`](e09_ecarts.csv), [`e09_placebos.csv`](e09_placebos.csv), [`e09_verdicts.csv`](e09_verdicts.csv) · Protocole préenregistré : [`E09_replication_marches.md`](../../docs/protocoles/E09_replication_marches.md) (commit `44fbe31`)

## Question

E00, E03 et E04 n'ont porté que sur le Nasdaq-100 de 2008 à 2024. Leurs conclusions tiennent-elles sur des marchés jamais regardés ? D'abord et surtout : **le jump model apporte-t-il quelque chose de plus qu'un ciblage de volatilité ?** (H9, réfutée par E04 sur le Nasdaq-100). La réponse décide entre le Plan F et la suite du Plan B.

## Protocole

- **Marchés** : S&P 500, DAX (rendement total), Nikkei 225, FTSE 100. Données Yahoo du 18/12/2026, contrôlées dans [`qualite_marches.md`](../donnees/qualite_marches.md). Le CAC 40 est réservé au test final et n'a pas été chargé.
- **Découpage** : entraînement 1990–2007, test du 2008-01-01 au 2026-12-16, soit environ 19 ans.
- **Code** : celui d'E00, E03 et E04, **sans aucun changement de paramètre**. Délai d'exécution D+1, coût de 10 pb × |Δpoids| (stress ×2 et ×3), cash à 0 %. Le ciblage de volatilité vise la médiane d'entraînement de chaque marché.
- **Garde-fou** : appliquée au Nasdaq-100 avec le découpage d'E00, la chaîne redonne exactement les chiffres d'E04 et d'E00 B. Il a passé.
- **Décision principale, H9** : critère d'E04 sur chaque marché (écart de drawdown JM D+1 − ciblage de volatilité, IC par blocs de 250 jours ; Sharpe en blocs de 20 jours), puis conclusion si **au moins 3 marchés sur 4** vont dans le même sens. Les secondaires (H8, H17, H12, H7) suivent la même règle des 3 sur 4.
- **Prédiction écrite avant de lancer** : H9 réfutée sur au moins 3 marchés ; biais d'E00 significatif sur au moins 3 ; placebo non concluant sur au moins 2.

## Résultats (10 pb)

**Décision principale : JM D+1 − ciblage de volatilité**

| Marché | Écart de drawdown [IC 95 %] | Écart de Sharpe [IC 95 %] | Verdict H9 |
|---|---|---|---|
| S&P 500 | +3,2 pt [−13,9 ; +15,3] | −0,10 [−0,41 ; +0,16] | réfutée |
| DAX | +8,8 pt [−13,2 ; +27,9] | −0,25 [−0,60 ; +0,10] | réfutée |
| Nikkei 225 | +1,1 pt [−19,5 ; +19,5] | +0,00 [−0,31 ; +0,25] | réfutée |
| FTSE 100 | +1,4 pt [−15,8 ; +26,3] | −0,04 [−0,40 ; +0,28] | réfutée |

**H9 : RÉFUTÉE sur 4 marchés sur 4**, avec le même verdict à 20 et 30 pb. La prédiction est confirmée.

**Sharpe et drawdown maximal par marché**

| Variante | S&P 500 | DAX | Nikkei | FTSE |
|---|---|---|---|---|
| Buy & hold | 0,51 / −53 % | 0,38 / −54 % | 0,42 / −52 % | 0,23 / −46 % |
| Règle 200 jours | 0,61 / −25 % | 0,34 / −29 % | 0,22 / −38 % | **−0,20 / −56 %** |
| Règle 200 j + volatilité | 0,27 / −21 % | 0,17 / −18 % | 0,20 / −36 % | −0,17 / −50 % |
| Ciblage de volatilité | 0,62 / −25 % | 0,32 / −39 % | 0,36 / −41 % | 0,10 / −31 % |
| **JM D+1** | 0,52 / −22 % | **0,07** / −30 % | 0,36 / −40 % | **0,06** / −29 % |
| HMM D+1 | 0,30 / −22 % | **−0,13** / −48 % | 0,38 / −38 % | **−0,19** / −40 % |
| JM × ciblage de volatilité | 0,45 / −20 % | 0,06 / −31 % | 0,31 / −40 % | 0,02 / −29 % |
| *JM B (anticipe : `predict()` d'un bloc)* | *1,14 / −10 %* | *0,93 / −15 %* | *0,91 / −20 %* | *0,73 / −9 %* |

**Hypothèses secondaires**

| | S&P 500 | DAX | Nikkei | FTSE | Conclusion (3 sur 4) |
|---|---|---|---|---|---|
| H8 · placebos A battus (HMM / JM) | 96,5 % / 98,4 % ✅ | 31,8 % / 93,2 % ~ | 77,3 % / 67,0 % ❌ | 50,7 % / 81,9 % ~ | **Non concluant** |
| H17 · JM − règle 200 j + vol | non réfutée | non réfutée | non réfutée | non réfutée | **Non réfutée** (FTSE : réfutée à 20 et 30 pb) |
| H12 · biais JM B − JM C, Sharpe [IC] | +0,62 [+0,39 ; +0,87] | +0,86 [+0,56 ; +1,11] | +0,55 [+0,35 ; +0,75] | +0,67 [+0,47 ; +0,91] | **Non réfutée (4/4)** |
| H7 · drawdown JM / drawdown B&H | 0,41 | 0,56 | 0,77 | 0,64 | **Non réfutée (4/4)** |

Le biais du HMM (Viterbi d'un bloc − filtre) est aussi significatif sur les 4 marchés (Sharpe +0,12 à +0,46).

**Contre le buy & hold** : aucune variante n'a un écart de Sharpe significatif sur aucun des 4 marchés.

> **Note E35 (21/12/2026)** : cette phrase ne vaut que pour « significativement **mieux** ». Dans les intervalles publiés, le HMM D+1 et le HMM progressif sur le DAX, et la règle 200 jours (avec ou sans volatilité) sur le FTSE, font significativement moins bien que le buy & hold en Sharpe. Avec un bootstrap circulaire ([E35](e35_recalcul.md)), 8 intervalles d'E09 changent de statut près de zéro (HMM et règle 200 jours + volatilité sur le FTSE ; HMM D+1 − ciblage et HMM Viterbi − HMM D+1 sur le S&P 500), sans effet sur les verdicts. Sur le drawdown, seul le ciblage de volatilité sur le S&P 500 a un IC qui exclut zéro. Les autres baisses de drawdown, souvent fortes en estimation ponctuelle, ne sont pas significatives avec des blocs de 250 jours.

## Ce qu'on en retient

1. **Le détecteur ne montre aucun avantage mesurable sur le ciblage de volatilité, nulle part** (0 marché sur 4, plus le Nasdaq-100 dans E04). Selon la règle d'arrêt du registre, on n'ajoute ni régimes ni paramètres. **Il faut lire ce résultat honnêtement** : c'est une absence de preuve, pas une preuve d'absence. Les IC de drawdown vont de −20 à +28 points, et les estimations ponctuelles sont même légèrement favorables au JM sur les 4 marchés (+1 à +9 points). Avec ces données, un avantage de moins de 15 à 20 points de drawdown est indétectable.
2. **Le résultat le plus robuste du projet est le biais d'anticipation.** Décoder le test d'un bloc avec `predict()` ajoute +0,55 à +0,86 de Sharpe au jump model, avec des IC loin de zéro sur les 4 marchés. Sur le DAX, cela fait passer un Sharpe de 0,07 à 0,93. E00 se réplique, et c'est la contribution à mettre en avant.
3. **Le placebo d'E03 ne se réplique pas.** Le timing du détecteur ne bat le hasard de façon nette que sur le S&P 500 (et le Nasdaq-100). Sur le DAX, le HMM fait pire que 68 % des placebos, et sur le Nikkei les deux modèles sont sous 80 %. Le résultat d'E03 tenait bien à un épisode chanceux, l'automne 2008 sur le Nasdaq-100.
4. **La supériorité du HMM vue sur le Nasdaq-100 était du bruit.** Sur le DAX et le FTSE, le HMM a un Sharpe négatif (−0,13 et −0,19) : il sort trop souvent et rate les reprises.
5. **La règle 200 jours n'est pas robuste non plus** (R33 était bien du bruit) : sur le FTSE, Sharpe −0,20 et drawdown **pire** que le buy & hold (−56 % contre −46 %).
6. **Hors des marchés américains, rien ne bat le buy & hold en Sharpe**, et les détecteurs perdent nettement sur le DAX et le FTSE. La seule régularité est que **toutes les stratégies de sortie réduisent le drawdown en estimation ponctuelle**. La plus régulière est le ciblage de volatilité : drawdown plus faible sur les 4 marchés, Sharpe proche du buy & hold, et 3 lignes de code.

## Limites

- **Faible puissance sur le drawdown** (point 1). Les IC par blocs de 250 jours sont indicatifs, car le drawdown dépend du chemin, et ils sont larges.
- **Marchés corrélés** : 2008, 2020 et 2022 sont communs aux 4 marchés. Ce ne sont pas 4 expériences indépendantes.
- **Paramètres réglés sur le Nasdaq-100** (pénalité de 50, variables de l'exemple jumpmodels), appliqués tels quels ailleurs, ce qui est voulu par le protocole. Un détecteur réglé marché par marché (Shu et al. 2024 choisissent la pénalité par validation glissante) pourrait faire mieux. C'est la piste R29, et elle exigerait un nouveau protocole et de nouvelles données vierges.
- **Cash à 0 %** : pénalise toutes les sorties de marché, surtout en 2023–2026. Indices de prix sans dividendes, sauf le DAX.
- Un seul ajustement des modèles (1990–2007), sans réentraînement sur 19 ans de test : un détecteur réentraîné pourrait se comporter autrement (P27).
- Le compteur d'essais atteint **70**. Aucun Sharpe n'est revendiqué comme découverte, donc pas de DSR à calculer, mais tout futur « bon » résultat devra être corrigé de ce nombre.
