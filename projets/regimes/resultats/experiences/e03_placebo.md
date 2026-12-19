# E03 — Le timing du détecteur vaut-il mieux que le hasard ?

Code : [`experiences/e03_placebo.py`](../../experiences/e03_placebo.py) · Tests : [`tests/test_e03_placebo.py`](../../tests/test_e03_placebo.py) · Données brutes : [`e03_placebo.csv`](e03_placebo.csv) · Protocole préenregistré : [`E03_placebo.md`](../../docs/protocoles/E03_placebo.md) (commit `1b4b1e8`)

## Question

Dans E00, le détecteur honnête divise presque par deux le drawdown du Nasdaq-100. Est-ce parce qu'il sort du marché **aux bons moments**, ou seulement parce qu'il est hors marché une partie du temps ? C'est l'hypothèse H8, piste P28.

## Protocole

- **Signaux** : ceux d'E00 sans aucun changement, HMM filtré et JM `predict_online`, avec **un jour de délai** (D+1, la référence honnête depuis le 18/12/2026). Nasdaq-100, test de 2008 à septembre 2024.
- **Placebo A (principal)** : on découpe les positions en épisodes « investi » et « hors marché », puis on mélange leur ordre. Nombre d'épisodes, durées, part investie et nombre de bascules sont exactement ceux du détecteur. Seul le placement dans le temps change.
- **Placebo B (secondaire)** : durées tirées avec remise. La part investie n'est préservée qu'en moyenne.
- 10 000 placebos par modèle et par type, graine 20261218. Même backtest qu'E00 : 10 pb par bascule, cash à 0 %. Stress à 20 et 30 pb.
- **Métrique principale** : la part des placebos A dont le drawdown maximal est **plus profond** que celui du détecteur. Les égalités comptent comme non battues.
- **Décision fixée à l'avance** : H8 non réfutée si cette part atteint au moins 95 % pour les deux modèles, réfutée si elle est sous 80 % pour les deux, non concluant sinon.
- **Prédiction écrite avant de lancer** : non réfuté pour le JM, non concluant ou réfuté pour le HMM.

## Résultats (10 pb)

| | HMM | JM |
|---|---|---|
| Épisodes investis / hors marché | 18 / 18 | 10 / 10 |
| Part investie | 72 % | 84 % |
| Drawdown max du détecteur | −25,7 % | −31,9 % |
| Drawdown des placebos A : médiane [5 % ; 95 %] | −47,8 % [−51,2 % ; −28,0 %] | −49,6 % [−49,6 % ; −32,8 %] |
| **Placebos A battus sur le drawdown (métrique principale)** | **98,5 %** | **95,8 %** |
| Idem à 20 pb / 30 pb | 98,4 % / 98,4 % | 95,3 % / **94,2 %** |
| Placebos B battus sur le drawdown | 97,9 % | 98,0 % |
| Placebos A battus sur le Sharpe | 86,7 % | 81,1 % |
| Placebos A battus sur le Calmar | 87,4 % | 85,2 % |
| Placebos A battus sur le rendement 2008 | 71,8 % | 79,9 % |
| Placebos A battus sur le rendement 2022 | 84,7 % | 85,0 % |

**Verdict de la règle préenregistrée : H8 non réfutée** (98,5 % et 95,8 %, tous deux ≥ 95 %). Ma prédiction était fausse pour le HMM.

**D'où vient le résultat** (analyse descriptive faite après coup, qui n'est pas une variante) :
- Le drawdown du buy & hold (−49,6 %) se creuse du 5 juin au 20 novembre 2008. Sur cette fenêtre, **54 % (HMM) et 56 % (JM) des placebos sont investis plus de 90 % du temps**. Leur drawdown est alors celui du buy & hold, et c'est ce que montre la médiane des placebos du JM (−49,6 %).
- Le HMM n'est investi que **5 %** de cette fenêtre. Le JM l'est **46 %** : il sort tard, et son propre creux s'étale de janvier 2008 à mai 2009.
- Hors 2008 et premier trimestre 2009, les deux détecteurs ont un drawdown d'environ −25 %.

## Ce qu'on en retient

1. **Le timing de sortie vaut mieux que le hasard sur le drawdown**, selon la règle fixée à l'avance. Ce n'est pas qu'une baisse d'exposition : à durées et part investie identiques, des sorties placées au hasard font nettement pire dans la très grande majorité des cas.
2. **Mais la preuve repose sur un seul épisode.** La métrique principale revient presque à la question « le détecteur était-il dehors pendant l'automne 2008 ? ». Le HMM l'était presque entièrement, le JM à moitié. Un épisode, c'est un tirage.
3. **Le JM est à la limite.** 95,8 % à 10 pb, 94,2 % à 30 pb. Le stress des coûts ne compte pas dans la décision (protocole), mais un critère à 95 % franchi de 0,8 point ne doit pas être présenté comme un résultat solide.
4. **Le timing ne se voit pas sur le Sharpe** (81 à 87 % des placebos battus), ni sur le rendement de 2008 pris seul (72 à 80 %). Le gain est une réduction du pire épisode, en cohérence avec E00. Il ne s'agit pas d'une meilleure performance en général.
5. **Le HMM fait mieux que le JM ici, au rebours d'E00 et de Shu et al. 2024.** C'est une surprise, donc du bruit jusqu'à preuve du contraire. Elle tient à un seul épisode : le HMM, plus nerveux, est sorti plus tôt en 2008.

## Limites

- **Un seul marché, une seule crise décisive.** H8 n'est pas « robuste » au sens du registre (au moins 2 marchés sur 3). La réplication relève de H12 (session 6).
- **Période déjà vue** : E00 a évalué ces mêmes signaux sur 2008–2024, et c'est son bon drawdown qui a motivé E03. Le biais de sélection est réel, même si aucun paramètre n'a été choisi ici.
- **E03 ne dit pas pourquoi le timing marche.** Un simple prévisionniste de volatilité sortirait peut-être aussi en 2008 : c'est la question d'E04.
- Le placebo garde l'état de départ du détecteur. À cause du délai D+1, les 2 premiers jours du test sont hors marché par construction : c'est un épisode de 2 jours mêlé aux autres, d'effet négligeable.
- Indice de prix sans dividendes, cash non rémunéré, indice non investissable (comme E00). Coûts de crise non modélisés (E05).
- Les tests de troncature et les tests d'E03 sont des contrôles, pas des preuves d'absence d'anticipation (Fonseca 2026).
