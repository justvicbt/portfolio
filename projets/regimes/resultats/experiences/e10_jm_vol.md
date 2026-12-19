# E10 — Le JM ajoute-t-il quelque chose au ciblage de volatilité ?

Code : [`experiences/e10_jm_vol.py`](../../experiences/e10_jm_vol.py) · Tests : [`tests/test_e10_jm_vol.py`](../../tests/test_e10_jm_vol.py) · Données brutes : [`e10_metriques.csv`](e10_metriques.csv), [`e10_ecarts.csv`](e10_ecarts.csv), [`e10_verdicts.csv`](e10_verdicts.csv) · Protocole préenregistré : [`E10_jm_vol_nouveaux_marches.md`](../../docs/protocoles/E10_jm_vol_nouveaux_marches.md) (commit `d2058f4`, validé par Victor le 19/12/2026)

## Question

Le JM seul ne fait pas mieux que le ciblage de volatilité (H9 réfutée sur 5 marchés). Multiplier la position du ciblage de volatilité par le signal du JM réduit-il le drawdown de façon mesurable **par-dessus** la volatilité, sur des marchés jamais regardés ? (H47, piste R32)

## Protocole

- **Marchés principaux, jamais regardés** : Hang Seng, S&P/TSX composite, SMI (Yahoo, indices de prix), test du 2008-01-01 au 2026-12-16, entraînement de 1990 (SMI : novembre 1990) à 2007.
- **Marchés secondaires, déjà vus** : Nasdaq-100, S&P 500, DAX, Nikkei 225, FTSE 100 (confirmatoire : le JM × vol y était déjà connu en estimation ponctuelle).
- **Code d'E09 sans changement de paramètre** : ciblage de volatilité, JM D+1, JM × ciblage de volatilité ; exécution à t+2 ; 10 pb, stress à 20 et 30 pb.
- **Décision (règle de H9)** : un marché soutient H47 si l'IC de l'écart de drawdown JM × vol − vol (blocs de 250 jours) est entièrement > 0 ; il la réfute si cet IC et celui du Sharpe (blocs de 20 jours) contiennent zéro ou sont négatifs. Conclusion à 2 marchés sur 3.
- **Prédiction écrite avant de lancer** : H47 réfutée sur au moins 2 marchés sur 3.
- **Garde-fou** : sur les 5 marchés déjà vus, les 3 variantes redonnent à 1e-9 près les chiffres d'E04 et d'E09. Il a passé avant le calcul des nouveaux marchés.

## Résultats

**Décision principale : JM × ciblage de vol − ciblage de vol seul, 10 pb, 3 nouveaux marchés**

| Marché | Écart de drawdown [IC 95 %] | Écart de Sharpe [IC 95 %, blocs 20 j] | Verdict |
|---|---|---|---|
| Hang Seng | +20,6 pt [−13,9 ; +49,8] | +0,06 [−0,38 ; +0,44] | réfutée |
| TSX | +10,0 pt [−7,9 ; +25,4] | −0,00 [−0,43 ; +0,36] | réfutée |
| SMI | +2,1 pt [−25,1 ; +29,5] | −0,25 [−0,65 ; +0,12] | réfutée |

**H47 : RÉFUTÉE sur 3 marchés sur 3**, avec le même verdict à 20 et 30 pb et avec des blocs de Sharpe de 60 et 120 jours. La prédiction est confirmée. Comme écrit dans le protocole, « réfutée » veut dire ici **absence de preuve** d'un gain, pas preuve qu'il n'y en a pas : les IC de drawdown font de 33 à 64 points de large.

**Sharpe et drawdown maximal sur les nouveaux marchés (10 pb)**

| Variante | Hang Seng | TSX | SMI |
|---|---|---|---|
| Buy & hold | 0,07 / −60 % | 0,36 / −50 % | 0,26 / −48 % |
| Ciblage de volatilité | **−0,05 / −59 %** | 0,37 / −26 % | 0,19 / −31 % |
| JM D+1 | 0,02 / −43 % | 0,43 / −17 % | **−0,05** / −30 % |
| JM × ciblage de vol | 0,01 / −39 % | 0,37 / −16 % | −0,06 / −29 % |

**Secondaires**
- **JM D+1 − vol (H9) sur les 3 nouveaux marchés** : réfutée 3/3 (drawdown +16,9, +9,4 et +1,1 pt, IC contenant zéro). H9 est maintenant réfutée sur 8 marchés.
- **JM × vol − vol sur les 5 marchés déjà vus** (confirmatoire) : aucun IC n'exclut zéro.

| Marché déjà vu | Écart de drawdown [IC 95 %] | Écart de Sharpe [IC 95 %] |
|---|---|---|
| Nasdaq-100 | +3,2 pt [−3,9 ; +15,0] | −0,01 [−0,22 ; +0,20] |
| S&P 500 | +5,3 pt [−13,4 ; +16,4] | −0,16 [−0,47 ; +0,10] |
| DAX | +7,8 pt [−13,0 ; +27,8] | −0,26 [−0,62 ; +0,09] |
| Nikkei 225 | +1,6 pt [−19,2 ; +19,0] | −0,04 [−0,34 ; +0,19] |
| FTSE 100 | +1,7 pt [−14,6 ; +26,2] | −0,08 [−0,43 ; +0,25] |

## Contrôles après coup (descriptifs, aucun essai compté)

**1. Le même signe sur 8 marchés sur 8.** L'estimation ponctuelle de l'écart de drawdown est en faveur du JM × vol sur les 8 marchés (de +1,6 à +20,6 points), alors que l'écart de Sharpe est négatif ou nul sur 7 d'entre eux. C'est tentant à lire comme un vrai effet trop faible pour être détecté marché par marché. Mais ce n'était pas le critère préenregistré, les marchés sont corrélés (2008 et 2020 frappent partout en même temps) et les 5 premiers étaient déjà connus. Je le note comme piste (R34), pas comme résultat.

**2. Le JM évite 2008 parce qu'il est déjà dehors au début du test.** Sur les 3 nouveaux marchés, le JM D+1 est investi à 0 % du 1er janvier 2008 jusqu'à mi-2009 (fin 2009 sur le TSX), sans aucune bascule en 2008. Fin 2007 était déjà agitée, et le filtre en ligne commence le test en régime baissier. Ce n'est pas une anticipation (la chaîne est auditée, l'ajustement s'arrête en 2007), mais c'est en partie une **chance de calendrier** : avec un test commençant plus tôt, rien ne dit qu'il serait sorti à temps (non vérifié). Son drawdown maximal vient alors des baisses lentes, avec des allers-retours : Hang Seng de 2018 à 2025, SMI de 2013 à 2026 (13 ans sous l'eau, Sharpe −0,05).

**3. Les drawdowns comparés ne sont pas les mêmes épisodes.** Sur le Hang Seng, le pire épisode du buy & hold est 2008 (−60 %), celui du ciblage de vol et du JM × vol est la baisse de 2018 à 2024. Sur le TSX, celui du ciblage de vol est 2014–2016 (pétrole), celui du JM × vol 2021–2024. L'écart de drawdown maximal compare donc des crises différentes.

**4. Le ciblage de volatilité ne protège pas d'une baisse lente.** Sur le Hang Seng, il ne réduit presque pas le drawdown (−59 % contre −60 %) et son Sharpe est négatif : la baisse de 2018 à 2024 s'est faite sans pic de volatilité assez fort pour réduire la position. C'est une limite connue de cette règle, et un point à garder en tête pour le Plan F.

## Revue du backtest (avant d'y croire)

1. **Anticipation** : les 3 signaux viennent de la chaîne auditée sur 604 dates (colonnes 3, 4 et 7 propres). Pas de nouveau signal. Le JM hors du marché en 2008 a été vérifié : il l'est dès le premier jour du test, ce qui exclut une sortie « parfaite » au bon moment. ✔
2. **Coûts** : 10, 20 et 30 pb, verdicts identiques. ✔
3. **Essais multiples** : préenregistré, validé, 9 essais (compteur 90 → 99). Aucun Sharpe revendiqué, pas de DSR. ✔
4. **Statistiques** : écarts appariés avec IC, blocs de 20, 60 et 120 jours pour le Sharpe, mêmes conclusions. Puissance faible, assumée dans le protocole. ✔ sous réserve
5. **Référence** : c'est l'objet même d'E10 (JM × vol contre vol seul). ✔
6. **Placebo** : non fait (non prévu). Le contrôle 2 montre que le timing du JM en 2008 tient au calendrier.
7. **Robustesse** : 3 marchés nouveaux + 5 déjà vus, verdict identique partout. Pas de paramètres voisins (pénalité fixée par E00).
8. **Concentration** : chaque drawdown maximal repose sur un seul épisode, et pas le même selon la variante. ✘ (limite)
9. **Réalisme** : indices de prix, sans dividendes ni change ; exécution à t+2.

**Verdict de la revue : tient** (H47 réfutée au sens de la règle de H9 : aucune preuve que le JM ajoute quelque chose au ciblage de volatilité). La réserve est la puissance : un gain de quelques points de drawdown resterait invisible avec ces IC.

## Ce qu'on en retient

- Sur 8 marchés, ni le JM seul ni le JM × vol ne font mieux de façon mesurable que le ciblage de volatilité seul. **Le ciblage de volatilité seul reste la stratégie du Plan F**, comme écrit d'avance dans le protocole.
- Le signe constant de l'écart de drawdown (8 sur 8) est la seule chose qui plaide pour le JM. Pour le tester, il faudrait un critère qui a de la puissance, fixé à l'avance (R34).
- Le ciblage de volatilité a un angle mort : une baisse lente et peu volatile (Hang Seng 2018–2024). Le forward test devra le surveiller.

## Limites

- Faible puissance : IC de drawdown de 33 à 64 points de large.
- Un épisode par marché et par variante fait le drawdown maximal ; les épisodes diffèrent entre variantes.
- Le timing du JM en 2008 dépend de la date de début du test.
- Paramètres hérités du Nasdaq-100 (pénalité 50).
- Indices de prix, sans dividendes, sans frais ni change.
- Le verrou du script a été corrigé après la validation et avant le lancement (voir les écarts au protocole).
