# E04 — Le détecteur bat-il une règle simple et un ciblage de volatilité ?

Code : [`experiences/e04_reference.py`](../../experiences/e04_reference.py) · Tests : [`tests/test_e04_reference.py`](../../tests/test_e04_reference.py) · Données brutes : [`e04_reference.csv`](e04_reference.csv), [`e04_ecarts.csv`](e04_ecarts.csv) · Protocole préenregistré : [`E04_reference.md`](../../docs/protocoles/E04_reference.md) (commit `2df18a3`)

## Question

E03 montre que le détecteur sort du marché au bon moment, du moins en 2008. Est-ce parce qu'il détecte un régime, ou parce qu'il réagit à la volatilité, ce qu'une règle bien plus simple ferait aussi ? Ce sont les hypothèses H9 (le détecteur apporte plus qu'un ciblage de volatilité) et H17 (une règle simple fait aussi bien), piste P31.

## Protocole

- Nasdaq-100, test de 2008 à septembre 2024. Toutes les variantes décident à la clôture de t avec des données ≤ t, puis s'appliquent avec **un jour de délai** (rendement de t+2). Coût de 10 pb × |variation du poids|, stress à 20 et 30 pb.
- **Variantes** :
  1. règle 200 jours ;
  2. règle 200 jours + volatilité 20 j sous sa médiane des 3 dernières années ;
  3. ciblage de volatilité, poids = min(1 ; σ*/σ̂), avec σ* = 21,4 % (médiane de l'entraînement) ;
  4. JM D+1 ;
  5. HMM D+1 ;
  6. HMM progressif ;
  7. JM × ciblage de volatilité.
  
  Aucun paramètre optimisé.
- **Métrique principale** : écart apparié de drawdown maximal (JM − concurrent ; positif = JM moins profond), IC à 95 % par bootstrap par blocs de 250 jours. **Décision portée par le JM D+1 seul.**
- **Prédiction écrite avant de lancer** : H9 réfutée (la volatilité fait l'essentiel), H17 non réfutée.

## Résultats (10 pb)

| Variante | Drawdown max | Sharpe | Calmar | 2008 | 2022 | Rotation / an | Part investie |
|---|---|---|---|---|---|---|---|
| 0 · Buy & hold | −49,6 % | 0,70 | 0,29 | −41,9 % | −33,0 % | — | 100 % |
| 1 · Règle 200 jours | **−22,5 %** | 0,72 | **0,47** | −12,3 % | −17,1 % | 7,0 | 79 % |
| 2 · Règle 200 j + volatilité | −23,1 % | 0,54 | 0,23 | 0,0 % | 0,0 % | 9,2 | 49 % |
| 3 · Ciblage de volatilité | −32,1 % | **0,84** | 0,44 | −27,4 % | −27,4 % | 3,0 | 91 % |
| 4 · **JM D+1** | −31,9 % | 0,79 | 0,40 | −27,6 % | −17,2 % | 1,1 | 84 % |
| 5 · HMM D+1 | −25,7 % | 0,81 | 0,42 | −8,6 % | −11,2 % | 2,1 | 72 % |
| 6 · HMM progressif | −25,9 % | 0,81 | 0,42 | −9,5 % | −11,2 % | 2,3 | 72 % |
| 7 · JM × ciblage de volatilité | −28,8 % | 0,84 | 0,43 | −25,0 % | −15,7 % | 2,7 | 81 % |

**Écarts appariés qui décident (JM D+1 − concurrent)**

| Comparaison | Coût | Écart de drawdown [IC 95 %, blocs 250 j] | Écart de Sharpe [IC 95 %, blocs 20 j] |
|---|---|---|---|
| JM − ciblage de volatilité (H9) | 10 pb | +0,2 pt [−8,2 ; +12,7] | −0,05 [−0,27 ; +0,15] |
| | 30 pb | +0,4 pt [−7,8 ; +13,1] | −0,03 [−0,25 ; +0,18] |
| JM − règle 200 j + volatilité (H17) | 10 pb | −8,8 pt [−22,6 ; +14,6] | +0,25 [−0,13 ; +0,67] |
| | 20 pb | −6,9 pt [−20,9 ; +19,2] | +0,33 [−0,06 ; +0,76] |
| | 30 pb | −5,0 pt [−19,1 ; +24,6] | **+0,42 [+0,01 ; +0,85]** |

Avec des blocs de 60 et 120 jours, les IC de Sharpe des comparaisons qui décident gardent le même signe et contiennent toujours zéro à 10 pb (voir `e04_ecarts.csv`).

**Verdicts de la règle préenregistrée** : **H9 réfutée**, car ni le drawdown ni le Sharpe ne donnent un avantage significatif au JM sur le ciblage de volatilité. **H17 non réfutée** à 10 pb : la règle 200 jours + volatilité fait jeu égal avec le JM.

**Contre le buy & hold** (secondaire) : seuls le ciblage de volatilité (+17,5 pt, IC [+3,3 ; +23,1]), le JM (+17,6 pt, IC [+0,5 ; +28,4]) et le JM × volatilité (+20,7 pt, IC [+2,6 ; +31,1]) réduisent le drawdown avec un IC qui exclut zéro. Aucune variante n'a un écart de Sharpe significatif avec des blocs de 20 jours.

> **Note E35 (21/12/2026)** : avec un bootstrap à blocs circulaires ([E35](e35_recalcul.md)), l'IC du JM contre le buy & hold devient [−1,1 ; +28,0] et contient zéro ; celui du Sharpe ciblage − buy & hold à blocs de 120 jours aussi ([−0,010 ; +0,295]). Secondaires, sans effet sur les verdicts.

## Ce qu'on en retient

1. **Le jump model ne fait pas mieux qu'un ciblage de volatilité de 3 lignes.** Le drawdown est le même à 0,2 point près, et le Sharpe du ciblage est un peu meilleur, sans écart significatif. Ma prédiction est confirmée : sur ce marché et cette période, le détecteur se comporte comme un prévisionniste de volatilité. Selon la règle d'arrêt du registre (H9 en échec), **on n'ajoute ni régimes ni paramètres** : la référence simple (Plan F) devient le candidat par défaut pour la production. Il faut le confirmer sur d'autres marchés (H12).
2. **La règle 200 jours seule a le meilleur drawdown (−22,5 %) et le meilleur Calmar**, sans aucun modèle. Ce n'était pas une comparaison décisive, et c'est une surprise, donc du bruit jusqu'à preuve du contraire. Elle tient surtout à 2008 : la règle n'y était investie que 17 % du temps.
3. **H17 dépend des coûts.** La règle 200 jours + volatilité tourne beaucoup (9,2 par an) et sort trop souvent : 49 % de temps investi, absente pendant presque tout le rebond de 2020 (14 % du temps investi en 2020). À 30 pb, le JM la bat sur le Sharpe. Le « simple suffit » vaut pour la règle 200 jours seule, pas pour cette version.
4. **Le HMM fait encore mieux que le JM** sur le drawdown (−25,7 %), comme dans E03. La décision ne porte pas sur lui, mais contre le ciblage de volatilité, son écart de drawdown n'est pas significatif non plus (+6,3 pt, IC [−10,3 ; +22,4]).
5. **Le HMM progressif n'apporte rien** par rapport au HMM 0/1 : ses résultats sont presque identiques. Cela suggère des probabilités filtrées le plus souvent proches de 0 ou de 1 (non vérifié directement).
6. **La combinaison JM × ciblage de volatilité** est la meilleure contre le buy & hold en drawdown. L'écart avec le ciblage seul n'a pas été testé dans ce protocole : ce sera une piste (R32), pas une conclusion.

## Limites

- **Un seul marché** et une période déjà vue par E00 et E03. H9 n'est réfutée que sur le Nasdaq-100 : elle doit être retestée sur les marchés de H12 avant que la décision « Plan F » soit définitive.
- **Les IC de drawdown sont indicatifs.** Rééchantillonner un drawdown recompose des trajectoires qui n'ont pas existé. Ils sont aussi très larges (environ 20 points), donc E04 a peu de puissance pour départager des stratégies sur le drawdown.
- **2008 et 2022 dominent encore** les drawdowns.
- La cible de volatilité (21,4 %) vient d'un entraînement (1990–2007) qui contient la bulle Internet. Une autre convention (par exemple 15 %) donnerait un ciblage plus défensif. Elle n'a pas été testée, volontairement.
- Pas de zone de non-transaction pour le ciblage de volatilité (P19), ce qui le pénalise légèrement.
- Les règles calculées sur l'historique complet ont des poids dès le premier jour du test. Les détecteurs d'E00 sont hors marché les 2 premiers jours (convention d'E00) : asymétrie négligeable.
- Indice de prix sans dividendes, cash non rémunéré.
