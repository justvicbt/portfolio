# E13 — Rendement total et cash rémunéré : une conclusion s'inverse-t-elle ?

Code : [`experiences/e13_rendement_total.py`](../../experiences/e13_rendement_total.py) · Tests : [`tests/test_e13_rendement_total.py`](../../tests/test_e13_rendement_total.py) · Données brutes : [`e13_metriques.csv`](e13_metriques.csv), [`e13_ecarts.csv`](e13_ecarts.csv), [`e13_controles.csv`](e13_controles.csv), [`e13_verdict.csv`](e13_verdict.csv) · Protocole préenregistré : [`E13_rendement_total.md`](../../docs/protocoles/E13_rendement_total.md) (commit `6896970`, validé par Victor le 19/12/2026)

## Question

Tous les backtests utilisaient des indices de prix (sans dividendes) et un cash à 0 %. Avec des rendements réalistes, une conclusion décisive d'E04, E09, E10 ou E12 s'inverse-t-elle ? (H56, revue critique FAI-02)

## Protocole

- **États-Unis seulement** (seules données exactes gratuites) :
  - **S&P 500** : rendement total `^SP500TR` pour la part investie ;
  - **Nasdaq-100** : indice de prix (pas de série en rendement total gratuite) ;
  - **cash** : taux quotidien des bons du Trésor US à 1 mois (Kenneth French, RF, lu à partir de 1985 seulement), dernier taux prolongé sur les 32 dernières séances du S&P 500.
- **Positions inchangées** (celles d'E04, E09, E10). 10 pb.
- **Décision** : H56 réfutée si un seul des 18 contrôles change (statuts d'IC, verdicts H9 et H47, rang face aux placebos d'E12).
- **Prédiction écrite avant de lancer** : non réfutée, avec un point fragile connu (Sharpe ciblage − buy & hold sur le Nasdaq-100, IC [−0,017 ; +0,300]).
- **Garde-fou** : avec l'indice de prix et un cash à 0 %, la chaîne redonne les chiffres d'E04 et d'E09 à 1e-9 près. Il a passé.

## Résultats

**H56 : NON RÉFUTÉE. 0 changement sur 18 contrôles.** La prédiction est confirmée.

**Les écarts décisifs, avant → après (10 pb)**

| Marché | Comparaison | Écart de drawdown [IC 95 %] | Écart de Sharpe [IC 95 %, 20 j] |
|---|---|---|---|
| Nasdaq-100 | JM − vol (H9) | +0,2 → +0,6 pt [−8,0 ; +13,1] | −0,055 → −0,048 [−0,264 ; +0,163] |
| Nasdaq-100 | JM × vol − vol (H47) | +3,2 → +3,8 pt [−3,5 ; +15,7] | −0,005 → +0,005 [−0,206 ; +0,209] |
| Nasdaq-100 | vol − buy & hold | +17,5 → +17,7 pt [+3,4 ; +23,3] | +0,141 → +0,145 [**−0,010** ; +0,305] |
| S&P 500 | JM − vol (H9) | +3,2 → +3,0 pt [−12,6 ; +14,3] | −0,095 → −0,077 [−0,394 ; +0,181] |
| S&P 500 | JM × vol − vol (H47) | +5,3 → +5,1 pt [−11,0 ; +15,2] | −0,161 → −0,129 [−0,441 ; +0,133] |
| S&P 500 | vol − buy & hold | +28,2 → +28,3 pt [+4,2 ; +36,1] | +0,102 → **+0,152** [−0,045 ; +0,373] |

Placebos d'E12 battus par le ciblage (CDaR 95 %) : Nasdaq-100 99,5 % → 99,3 %, S&P 500 100 % → 99,8 %.

**Sharpe et drawdown maximal, avant → après**

| Variante | Nasdaq-100 (cash seul) | S&P 500 (rendement total + cash) |
|---|---|---|
| Buy & hold | 0,70 / −49,6 % → 0,70 / −49,6 % | 0,51 / −53,3 % → 0,61 / −51,8 % |
| Ciblage de volatilité | 0,84 / −32,1 % → 0,85 / −31,9 % | 0,62 / −25,1 % → 0,76 / −23,5 % |
| JM D+1 | 0,79 / −31,9 % → 0,80 / −31,3 % | 0,52 / −21,9 % → 0,68 / −20,5 % |
| JM × ciblage de vol | 0,84 / −28,8 % → 0,85 / −28,1 % | 0,45 / −19,7 % → 0,63 / −18,4 % |

## Ce que disent les chiffres

1. **Aucune conclusion ne bouge.** Les écarts changent de quelques dixièmes de point de drawdown et de quelques centièmes de Sharpe.
2. **Les dividendes relèvent tous les Sharpe du S&P 500** (+0,10 à +0,18), mais à peu près en proportion de l'exposition : les écarts entre stratégies varient peu.
3. **L'écart de Sharpe ciblage − buy & hold grandit sur le S&P 500** (+0,10 → +0,15) : le ciblage profite à la fois des dividendes (82 % investi en moyenne) et du cash rémunéré, avec une volatilité plus basse. Son IC contient toujours zéro.
4. **Le point fragile du Nasdaq-100 s'est rapproché de zéro sans le franchir** (borne basse −0,017 → −0,010).

## Revue du backtest (avant d'y croire)

1. **Anticipation** : positions inchangées (chaîne auditée) ; le taux du cash est un rendement réalisé du jour, comme le rendement de l'actif, pas un signal. Aucune ligne de RF antérieure à 1985 n'est lue (test). ✔
2. **Coûts** : 10 pb, comme les résultats comparés. ✔
3. **Essais multiples** : préenregistré, validé ; 8 essais (115 → 123). Aucun Sharpe revendiqué. ✔
4. **Statistiques** : mêmes bootstraps et mêmes graines que les résultats publiés. ✔
5. **Référence** : buy & hold en rendement total, comme les stratégies. ✔
6. **Placebo** : rang d'E12 recalculé, inchangé. ✔
7. **Robustesse** : 2 marchés seulement, un seul pays ; Nasdaq-100 sans dividendes.
8. **Concentration** : inchangée par rapport à E04/E09 (2008).
9. **Réalisme** : nettement meilleur (dividendes, cash), mais toujours sans frais de gestion ni fiscalité.

**Verdict de la revue : tient**, avec la réserve du périmètre (États-Unis, et Nasdaq-100 sans dividendes).

## Ce qu'on en retient

- Le biais « indices de prix et cash à 0 % » ne change aucune conclusion du projet sur les États-Unis. La revue avait raison de le demander, et la réponse est rassurante.
- Avec des rendements réalistes, le ciblage de volatilité sur le S&P 500 a un Sharpe de 0,76 contre 0,61 pour le buy & hold, et un drawdown maximal de −23,5 % contre −51,8 %. L'écart de Sharpe n'est toujours pas significatif.

## Limites

- Un seul pays ; les 6 autres marchés restent en indices de prix (sauf le DAX), faute de données gratuites.
- Nasdaq-100 sans dividendes (seul le cash est corrigé).
- Dernier taux prolongé sur 32 séances ; pas de frais de gestion d'ETF, pas de fiscalité.
