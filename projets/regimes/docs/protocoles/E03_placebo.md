# E03 — Test placebo : le timing du détecteur a-t-il de la valeur ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que les sections « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 18/12/2026 (brouillon de la session 2 complété). Choix validés par Victor le 18/12/2026 : placebo A principal, drawdown maximal comme métrique principale, seuils ≥ 95 % / < 80 %. **Statut : en attente de la validation finale et du commit par Victor.**
- **Hypothèse testée** : H8 ([registre](../hypotheses.md))
- **Piste** : P28 ([pistes](../pistes.md))

## Question
Le détecteur honnête d'E00 réduit le drawdown. Est-ce parce qu'il sort du marché **aux bons moments**, ou seulement parce qu'il est investi une partie du temps, avec des sorties de durée typique ?

## Hypothèse et prédiction
Si le timing a de la valeur, le drawdown maximal du détecteur doit être meilleur que celui de presque tous les placebos, c'est-à-dire des positions de mêmes durées placées au hasard.
Prédiction honnête, écrite avant de lancer : **non concluant ou réfuté pour le HMM, non réfuté pour le JM**. Avec seulement 2 grandes crises dans le test (2008 et 2022), un détecteur qui sort pendant 2008 se classe très haut, mais des placebos peuvent aussi tomber sur 2008 par hasard.

## Données
- Nasdaq-100 journalier, fichier `NDX.csv` d'E00 (indice de prix, sans dividendes). Entraînement 1990–2007, test 2008-01 → 2024-09. Mêmes dates que dans E00.
- **Signaux** : ceux d'E00, sans changement, pour le **HMM C** (filtre avant) et le **JM C** (`predict_online`), avec **un jour de délai d'exécution** (variante **D+1**, référence honnête retenue le 18/12/2026). La position du jour t+2 dépend du régime connu à la clôture de t.
- **Période déjà vue** : E00 a déjà évalué ces mêmes signaux sur 2008–2024. E03 ne choisit aucun paramètre et n'invente aucune stratégie : il teste seulement le timing de signaux déjà publiés. Ce n'est pas un test final au sens du plan (voir Q1 dans `questions_ouvertes.md`).
- **Interdit** : modifier les modèles, les variables, la pénalité ou le délai après avoir vu un résultat d'E03.

## Méthode
1. **Positions du détecteur** : la série 0/1 des positions D+1 sur le test, exactement celle du backtest d'E00 (`shift(2)`).
2. **Épisodes** : on découpe cette série en épisodes consécutifs « investi » et « hors marché », et on garde leurs durées en jours de bourse. Le premier et le dernier épisode sont coupés par les bornes du test : on les garde tels quels.
3. **Placebo A (principal), permutation des durées** : on mélange au hasard les durées des épisodes investis entre elles, puis celles des épisodes hors marché entre elles. On garde l'alternance et l'état de départ du détecteur. Cela préserve **exactement** le nombre d'épisodes, la distribution des durées, la part de temps investi et le nombre de bascules, donc aussi les coûts payés. Seul le placement dans le temps change.
4. **Placebo B (secondaire), tirage des durées** : on tire avec remise des durées dans les distributions empiriques investi et hors marché, en alternance, à partir d'un état de départ tiré au hasard (probabilité = part investie). On s'arrête à la longueur du test. La part investie et le nombre de bascules ne sont préservés **qu'en moyenne**.
5. **Backtest** : le même pour tous (fonction `mesures` d'E00) : rendement de l'indice les jours investis, 0 les jours hors marché (cash non rémunéré, comme dans E00), et 10 pb par changement de position. Les positions placebo sont déjà des positions : on ne les décale pas.
6. **Tirages** : **10 000 placebos** par type et par modèle, graine fixée (`20261218`).
7. **Rang** : pour chaque métrique, la part des placebos que le détecteur bat strictement (pour le drawdown : la part des placebos dont le drawdown maximal est **plus profond** que celui du détecteur). Les égalités comptent comme non battues.
8. **Stress des coûts** : on refait le calcul à 20 et 30 pb (×2, ×3). C'est un simple contrôle, sans effet sur la décision. Pour le placebo A, les coûts sont identiques à ceux du détecteur par construction, donc le rang ne peut presque pas changer.

**Pourquoi un placebo et pas un bootstrap ?** La question n'est pas « le détecteur bat-il le buy & hold » (déjà traitée dans E00 par écart apparié, IC [−0,22 ; +0,40]), mais « le placement de ses sorties vaut-il mieux que le hasard, à exposition égale ». La distribution des placebos tient lieu de distribution sous l'hypothèse nulle. C'est un test par permutation, dans l'esprit de Sullivan, Timmermann & White (1999).

**Anticipation** : les placebos utilisent les durées mesurées sur **tout** le test. C'est voulu : ils ne sont pas des stratégies, mais une référence appariée a posteriori. Cela les avantage plutôt (ils « connaissent » la part investie), donc le test est conservateur pour le détecteur. Le signal du détecteur lui-même est déjà couvert par les tests de troncature d'E00.

## Variantes et nombre d'essais
- Aucune nouvelle stratégie n'est évaluée : HMM D+1 et JM D+1 sont déjà comptés parmi les 15 essais d'E00.
- Par prudence, on note **4 variantes** au journal (2 modèles × 2 placebos). Compteur attendu : 15 → **19**.
- Le stress des coûts ne compte pas comme variante (même signal, même décision).

## Métriques
- **Principale (une seule)** : rang du **drawdown maximal** du détecteur dans la distribution du **placebo A**.
- Secondaires (rapportées, sans effet sur la décision) : rang du Sharpe net et du Calmar ; rendement cumulé en 2008 et en 2022 ; même chose pour le placebo B ; nombre de bascules (placebo B seulement) ; histogramme des distributions.

## Critère de décision (fixé à l'avance)
- **H8 non réfutée (le timing a de la valeur)** si le détecteur bat **au moins 95 %** des placebos A sur le drawdown **pour les deux modèles**.
- **H8 réfutée** si le détecteur bat **moins de 80 %** des placebos A sur le drawdown **pour les deux modèles**.
- **Non concluant** dans tous les autres cas, y compris un modèle au-dessus de 95 % et l'autre en dessous. Le résultat est alors rapporté modèle par modèle.
- Quelle que soit l'issue, **aucun résultat sur le Nasdaq-100 seul ne suffit** à valider H8 au sens « robuste » du registre (au moins 2 marchés sur 3). La réplication sur d'autres marchés relève de H12 (session 6).

## Tests à écrire avant le lancement (sur données simulées, jamais sur le test)
- Le placebo A préserve exactement l'ensemble des durées, la part investie et le nombre de bascules.
- Le placebo B produit une série de la bonne longueur, avec une part investie moyenne proche de celle d'origine sur de nombreux tirages.
- La fonction de rang donne bien 0 % et 100 % aux cas extrêmes.
- **Test du test** : sur une série simulée avec un krach connu, un signal « oracle » qui sort pendant le krach doit battre au moins 99 % des placebos A. Un signal tiré au hasard doit avoir un rang proche d'une loi uniforme (rang moyen entre 40 % et 60 % sur 200 signaux aléatoires).

## Risques et biais connus
- **Peu d'épisodes** : environ 19 bascules pour le JM et 35 pour le HMM sur 16,7 ans (d'après E00). Le placebo A reste riche (des millions de permutations), mais le drawdown maximal dépend surtout de **2008**.
- **Métrique extrême** : le drawdown maximal est un seul chiffre, porté par un seul épisode. C'est pour cela que le Calmar, le Sharpe et les rendements de 2008 et 2022 sont rapportés à côté.
- **Période non vierge** (voir Données).
- E03 ne dit pas **pourquoi** le timing marche. S'il marche, le détecteur peut n'être qu'un prévisionniste de volatilité : c'est la question d'E04.

## Pourquoi c'est important
Si H8 est réfutée, le détecteur n'est qu'un moyen compliqué de réduire l'exposition moyenne, et le Plan F (référence simple) devient le meilleur choix.

## Résultat
*(rempli après l'expérience, le 18/12/2026 — détail : [`e03_placebo.md`](../../resultats/experiences/e03_placebo.md))*

- Métrique principale (placebos A battus sur le drawdown, 10 pb) : **HMM 98,5 %, JM 95,8 %**. → **H8 non réfutée** selon le critère. La prédiction était fausse pour le HMM.
- Stress (sans effet sur la décision) : JM 95,3 % à 20 pb, **94,2 % à 30 pb** ; HMM 98,4 % aux deux.
- Secondaires : placebos B 97,9 % / 98,0 % ; Sharpe 86,7 % / 81,1 % ; Calmar 87,4 % / 85,2 %.
- Le résultat tient presque entièrement à l'automne 2008 (voir le fichier de résultat) : à considérer comme fragile jusqu'à la réplication (H12).

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*

Après le commit du protocole, et avant le lancement sur le test :
- **Test du test « oracle »** : le seuil de 99 % est gardé, mais la série simulée a changé deux fois. Avec 5 sorties de 20 jours, environ 5 % des permutations retombaient exactement sur le krach simulé (égalités). Avec des sorties plus longues que le krach, environ 1,5 % des placebos le recouvraient en entier, ce qui est la vraie loi nulle de cette série. Version retenue : les autres sorties sont plus courtes que le krach. Les deux constats sont notés dans le test.
- **Garde-fou ajouté** : le Sharpe recalculé du détecteur doit être égal à celui publié par E00 pour D+1 (à 1e-9 près). Il a passé.
- **Calmar** précisé : rendement annuel composé / |drawdown maximal|.

Après le lancement :
- **Histogramme** remplacé par les déciles de la distribution, affichés à l'exécution : matplotlib n'est pas une dépendance du projet.
- **Analyse descriptive a posteriori**, non prévue : part investie pendant la fenêtre du drawdown du buy & hold (5/6–20/11/2008), part des placebos investis à plus de 90 % sur cette fenêtre, drawdown hors 2008. Ce n'est pas une variante et cela ne change pas le verdict, mais c'est ce qui révèle la concentration du résultat.

Changements par rapport au brouillon de la session 2, faits **avant** tout lancement :
- signal D+1 au lieu de C (décision de Victor, 18/12/2026) ;
- placebo A pris comme placebo principal au lieu du B, parce que seul le A préserve exactement « même durée et même part investie » (formulation de H8) ;
- 10 000 tirages au lieu de 1 000, pour rendre le rang stable autour du seuil de 95 % (coût de calcul négligeable) ;
- critère exprimé en « part des placebos battus » plutôt qu'en « centile », définition des égalités, tests et stress des coûts ajoutés.
