# Registre des hypothèses

Une ligne par hypothèse. Chacune a un **test décisif** et un **seuil fixés avant** de regarder les données de test. Le statut ne change qu'après un essai noté dans le [journal](journal_essais.md).

**Statuts** : ⬜ à tester · 🔄 en cours · ✅ non réfutée (survit au test) · ❌ réfutée · ⏸ en attente de données.

**Seuils par défaut** (sauf mention contraire) :
- « significatif » = IC à 95 % d'un écart apparié (bootstrap par blocs de 20 jours, 2 000 tirages) qui exclut zéro ;
- « robuste » = même signe sur au moins 2 marchés sur 3 **et** sur la majorité des paramètres voisins ;
- coûts : 10 pb par changement de position, puis test de stress à coûts doublés.

## Hypothèses fondatrices (plan v2)

| # | Hypothèse | Test décisif | Seuil d'échec | Statut |
|---|---|---|---|---|
| H1 | Le détecteur identifie des régimes qui diffèrent vraiment (rendement, volatilité, autocorrélation) hors échantillon | Statistiques conditionnelles par régime sur le test, persistance moyenne des régimes | Différences de volatilité entre régimes non significatives, ou durée médiane < 10 jours | ⬜ |
| H2 | Chaque stratégie gagne dans « son » régime et perd ailleurs | Matrice stratégie × régime hors échantillon | La diagonale ne domine pas (Sharpe sur la diagonale ≤ hors diagonale pour la moitié des stratégies) | ⬜ |
| H3 | Le système avec détecteur bat, après coûts, la même allocation sans détecteur | Ablation : poids conditionnels contre poids fixes | Écart de Sharpe non significatif **et** drawdown non réduit de 20 % relatifs | ⬜ |
| H4 | L'avantage survit au délai de détection réel | Décaler le signal de 1, 3, 5 jours | Perte de plus de la moitié de l'avantage à 1 jour | 🔄 (E00 : délai sans effet mesurable sur le Nasdaq-100) |

## Mesure et biais

| # | Hypothèse | Test décisif | Seuil d'échec | Piste | Statut |
|---|---|---|---|---|---|
| H5 | Décoder les régimes d'un bloc (Viterbi, lissage, `predict()`) gonfle le Sharpe, même après un découpage entraînement/test propre | E00 : B − C apparié | IC contient zéro | — | ✅ E00 (+0,39 JM, +0,14 HMM) ; **répliqué** [E09](../resultats/experiences/e09_replication.md) sur 4 marchés sur 4 (JM +0,55 à +0,86 de Sharpe, HMM +0,12 à +0,46, tous significatifs) |
| H6 | La version honnête bat le buy & hold en Sharpe | E00 : C − buy & hold | IC contient zéro | — | ❌ E00 (non significatif) |
| H7 | La version honnête réduit le drawdown maximal | E00 | Drawdown ≥ 80 % de celui du buy & hold | — | ✅ E00 (−28 % contre −50 %) ; [E09](../resultats/experiences/e09_replication.md) : 4 marchés sur 4 (rapport 0,41 à 0,77, estimations ponctuelles ; IC contre le buy & hold non significatifs) |
| H8 | Le timing du détecteur a de la valeur au-delà de la part de temps investi | Placebo : 1 000 séquences aléatoires de même durée et de même part investie | Rang du détecteur < 95e centile | P28 | ✅ E03 sur Nasdaq-100 seul, mais **non concluant** sur 4 marchés [E09](../resultats/experiences/e09_replication.md) : ne passe que sur le S&P 500 ; réfutée sur le Nikkei. Non robuste |
| H9 | Le détecteur apporte plus qu'un ciblage de volatilité seul | Écart apparié détecteur − ciblage de volatilité | IC du Sharpe et du drawdown contient zéro | P31 | **non démontrée** sur 8 marchés (E04, E09, E10 ; règle d'E04, IC de drawdown et de Sharpe contenant zéro) : effet de drawdown inférieur à 13 à 49 pt selon le marché (bornes hautes des IC). Ancien libellé « réfutée » (NP-38) |
| H10 | Avec des coûts de crise réalistes (×2 à ×4), l'avantage survit | E05 : ciblage de volatilité (et JM D+1) sous coûts conditionnels, 5 marchés | Avantage sur le drawdown divisé par plus de 2 sur au moins 4 marchés sur 5 | P13 | ✅ non réfutée 5/5 ([E05](../resultats/experiences/e05_couts_crise.md), 19/12/2026) : le ciblage de vol garde 91 à 98 % de sa réduction de drawdown. Barème hypothétique ; ×3 permanent plus pénalisant (FTSE 0,54) |
| H11 | Les intervalles de confiance changent peu avec des blocs plus longs (60, 120 jours) | Bootstrap avec plusieurs tailles de bloc | Conclusion d'E00 inversée avec des blocs de 120 jours | — | ⬜ |
| H12 | Les résultats d'E00 tiennent sur d'autres marchés (S&P 500, Euro Stoxx, Nikkei, or, BTC) | Répliquer E00 | Biais d'anticipation non significatif sur la majorité des marchés | — | ✅ [E09](../resultats/experiences/e09_replication.md) : le biais d'E00 est significatif sur S&P 500, DAX, Nikkei, FTSE (4/4) |
| H13 | Une part importante des papiers de régimes qui backtestent utilisent des probabilités lissées ou un ajustement global | Lecture de 30 à 50 papiers | Moins de 10 % des papiers | P24 | ⬜ |

## Détecteur

| # | Hypothèse | Test décisif | Seuil d'échec | Piste | Statut |
|---|---|---|---|---|---|
| H14 | Le lissage à retard fixe réduit les fausses bascules à délai égal | E01 | Moins de 25 % de réduction **et** écart de Sharpe non significatif pour tout k | P1 | ⬜ |
| H15 | Le réentraînement sans alignement inverse les étiquettes dans plus de 2 % des cas | E02 | ≤ 2 % sur 3 marchés × 2 modèles | P2 | ⬜ |
| H16 | Sur données simulées, le jump model a un délai de détection plus court que le HMM à fausses bascules égales | E06 | Délai médian du JM ≥ celui du HMM | P25 | ⬜ |
| H17 | Une règle simple (prix contre moyenne 200 jours + volatilité contre médiane) fait aussi bien qu'un HMM ou un jump model | E04 : ablation | Le JM bat la règle de façon significative → l'hypothèse « simple suffit » est réfutée | — | ✅ E04 et [E09](../resultats/experiences/e09_replication.md) (4/4 à 10 pb). Fragile aux coûts (FTSE : réfutée à 20 et 30 pb). La règle 200 j seule n'est pas robuste (FTSE) |
| H18 | La corrélation moyenne ou l'absorption ratio réduit le délai de détection des crises | Délai sur les 5 grandes crises | Gain < 2 jours ou fausses bascules +20 % | P7 | ⬜ |
| H19 | Le ratio VIX/VIX3M est en avance sur les changements de régime | Corrélogramme croisé, ablation | Pas de pouvoir prédictif pour h > 0 | P8 | ⏸ |
| H20 | Réentraîner sur rupture bat le réentraînement à date fixe | Comparaison à nombre de réentraînements égal | IC contient zéro | P9 | ⬜ |
| H21 | Le désaccord entre détecteurs mesure mieux l'incertitude que l'entropie d'un seul | Corrélation avec les erreurs ex post | Corrélation désaccord-erreur ≤ corrélation entropie-erreur | P10 | ⬜ |
| H22 | Un HSMM réduit les fausses bascules mieux qu'une pénalité de saut | Simulateur + données réelles | Pas de réduction à délai égal | P11 | ⬜ |
| H23 | La combinaison d'échelles (semaine + jour) bat chaque échelle seule | Ablation | Pas de gain sur le meilleur des deux | P12 | ⬜ |
| H24 | La performance nette n'est pas monotone en fréquence de réentraînement | Grille jour / semaine / mois / trimestre / jamais | Courbe plate (tous les IC contiennent zéro) | P27 | ⬜ |
| H25 | Un détecteur entraîné sur panel généralise mieux à un marché jamais vu | Validation « un marché de côté » | Gain sur moins de 4 marchés sur 6 | P6 | ⏸ |
| H26 | Un détecteur actions transféré tel quel à BTC bat un détecteur BTC seul | Test 2018–2024 | Moins bon que le détecteur spécifique | P33 | ⬜ |
| H27 | Des étiquettes économiques (meta-labeling) prévisibles battent la persistance naïve | Classifieur causal avec CV purgée | Précision ≤ persistance | P14 | ⬜ |
| H28 | Un score de stress tiré de textes par un LLM apporte de l'information après la date de coupure du LLM | Évaluation strictement postérieure à la coupure | Pas de gain | P36 | ⏸ |

## Stratégies

| # | Hypothèse | Test décisif | Seuil d'échec | Piste | Statut |
|---|---|---|---|---|---|
| H29 | Le momentum de série temporelle (1-3-12 mois) survit aux coûts sur les indices actions depuis 1990 | Backtest walk-forward | Sharpe net ≤ 0 | — | ⬜ |
| H30 | Le retour à la moyenne court terme sur indices ne survit pas aux coûts de 10 pb | Backtest | Sharpe net > 0,3 de façon robuste → l'hypothèse est réfutée (bonne surprise) | — | ⬜ |
| H31 | Le ciblage de volatilité n'améliore le Sharpe qu'en régime de crise | Ciblage permanent contre conditionnel | Pas de différence | P16 | ⬜ |
| H32 | Une tendance courte réservée aux crises réduit le drawdown du portefeuille | Ablation | Drawdown non réduit, ou coût en Sharpe supérieur au gain | P18 | ⬜ |
| H33 | Le portage crypto coupé en crise améliore le ratio rendement/drawdown | Backtest sur données de funding | Pas d'amélioration | P17 | ⏸ |
| H34 | Le « slow momentum fast reversion » (Wood et al. 2021) survit au protocole honnête | Réplication | Sharpe net non significatif | P15 | ⬜ |
| H35 | Allouer selon des régimes de stratégies bat l'allocation selon des régimes de marché | Ablation à 3 bras | Moins bon sur 2 marchés sur 3 | P5 | ⬜ |

## Allocation et risque

| # | Hypothèse | Test décisif | Seuil d'échec | Piste | Statut |
|---|---|---|---|---|---|
| H36 | La pondération progressive par probabilité réduit le turnover sans coût en Sharpe par rapport à la bascule binaire | Ablation | Turnover non réduit de 30 % ou Sharpe en baisse significative | — | ⬜ |
| H37 | Réduire l'exposition totale selon l'entropie améliore le drawdown | λ choisi en validation | Moins de 10 % de réduction relative | P4 | ⬜ |
| H38 | Une zone de non-transaction calibrée sur les coûts bat des seuils arbitraires | Ablation | IC contient zéro | P19 | ⬜ |
| H39 | Le rebalancement partiel (Gârleanu-Pedersen) réduit le turnover de plus de 30 % sans perte de Sharpe | Ablation | Réduction < 30 % ou perte significative | P20 | ⬜ |
| H40 | Il existe un poids plancher optimal intérieur (ni 0 % ni 20 %) | Grille 0 / 5 / 10 / 15 / 20 % | Optimum au bord | P21 | ⬜ |
| H41 | Des seuils asymétriques (sortie rapide, retour lent) battent des seuils symétriques | Grille | Pas de gain sur le drawdown sans perte sur les rebonds | P32 | ⬜ |
| H42 | Un indicateur de dérive des variables anticipe les périodes de sous-performance | Rendement des 60 jours suivant une alerte | Pas de différence avec les autres périodes | P22 | ⬜ |

## Exécution

| # | Hypothèse | Test décisif | Seuil d'échec | Piste | Statut |
|---|---|---|---|---|---|
| H43 | Pour un signal journalier lent, exécuter à l'ouverture suivante plutôt qu'à la clôture coûte moins de 1 % par an | Backtest open/close | Écart > 1 % par an | P29 | ⬜ |
| H44 | Le slippage réel en forward test reste dans l'enveloppe modélisée | Comparaison quotidienne en forward | Slippage réel > 2 × modélisé | — | ⏸ |
| H45 | Les signaux live sont identiques aux signaux recalculés par le backtest | Comparaison quotidienne | Un seul écart non expliqué | — | ⬜ (protocole [E11](protocoles/E11_forward_vol_spx.md) rédigé le 19/12/2026 : forward de 40 séances du ciblage de vol sur le S&P 500 : validé, **démarré le 19/12/2026** (1re séance : clôture du 18/12)) |
| H46 | Un harnais dynamique durci (toutes les dates, perturbations multiples du futur) détecte toutes les fuites d'un corpus contrôlé sans fausse alerte, alors que la version minimale (troncature, 30 dates au hasard) en rate | E08 : corpus de 15 cas × 20 graines | Au moins une fuite manquée par la version durcie | P3 | ✅ non réfutée par [E08](../resultats/experiences/e08_harnais.md) (0/200 manquée, 0/100 fausse alerte ; la version minimale rate M1 13/20 et M2 20/20). Corpus construit par l'auteur : preuve d'existence, pas de fréquence |
| H47 | Le JM ajoute une réduction de drawdown par-dessus le ciblage de volatilité (JM × vol contre vol seul) | E10 : écart apparié JM × vol − vol sur 3 marchés jamais vus (Hang Seng, TSX, SMI), règle de H9 | IC de l'écart de drawdown et de Sharpe contient zéro (ou < 0) sur au moins 2 marchés sur 3 | R32 | **non démontrée** sur 3 marchés nouveaux ([E10](../resultats/experiences/e10_jm_vol.md)) : effet de drawdown inférieur à 25 à 50 pt selon le marché (bornes hautes des IC). Ancien libellé « réfutée » (NP-38) |
| H48 | Le timing du ciblage de volatilité réduit le drawdown au-delà de la même exposition moyenne | E12 : placebo des poids (permutation par blocs de 60 j) sur la CDaR à 95 %, 8 marchés | Le ciblage bat moins de 95 % de ses placebos sur au moins 6 marchés sur 8 | NP-07 | **non concluant** ([E12](../resultats/experiences/e12_placebo_vol.md), 19/12/2026) : 3 marchés sur 8 sur la CDaR (6 sur 8 sur le drawdown maximal) ; Hang Seng 5 %. Avantage net seulement sur le pire épisode ; mécanisme (krachs rapides contre baisses lentes) = conjecture à tester (H57 v2) |
| H49 | Le ciblage de volatilité figé réduit la CDaR face au buy & hold sur le marché US 1926–1984 (second test final) | E15, lancé une seule fois, en dernier, avec le CAC 40 | IC de l'écart de CDaR contenant zéro | NP-01 | ⬜ proposée par la revue critique du 19/12/2026 ; **D12 (21/12/2026)** : préenregistrée comme estimation (IC et borne), pas comme test |
| H50 | L'écart de drawdown JM × vol − vol seul est positif en moyenne sur 8 marchés (test conjoint, ferme R34) | E14 : bootstrap sur dates communes, vecteur conjoint ; ρ et n_eff rapportés | IC de l'écart moyen de CDaR contenant zéro | NP-05 | **non démontrée, effet moyen inférieur à 21 pt de CDaR** ([E14](../resultats/experiences/e14_conjoint.md), 20/12/2026 ; Δ̄ +6,7 pt, IC [−3,3 ; +21,0]) ; R34 fermée. Ancien libellé « réfutée » (NP-38). [E35](../resultats/experiences/e35_recalcul.md) (bootstrap circulaire) : IC [−2,4 ; +21,8], statut inchangé |
| H51 | Un autre estimateur de volatilité (HAR, GJR-GARCH, VIX) bat l'EWM span 20 en QLIKE et en tenue de cible, sans perte de CDaR | E16 : sélection sur entraînement + validation, une seule paire testée, Diebold-Mariano, DSR | Aucun gain significatif : on garde l'EWM | NP-02 | ⬜ proposée par la revue critique du 19/12/2026 |
| H52 | Un frein de drawdown par-dessus le ciblage de volatilité réduit la CDaR sans perdre les rebonds | E17 : paramètres du frein fixés d'avance | CDaR pas réduite de 10 % relatifs, ou rendement après les creux perdu plus que le gain | NP-03 | ⬜ proposée par la revue critique du 19/12/2026 ; prédiction [NP-28](../resultats/experiences/np28_autocorrelation.md) : coût en rendement espéré (ρ ≈ 0 à 20–60 j), rebonds perdus |
| H53 | Une borne conforme (ACI) de la volatilité réduit la CDaR à exposition moyenne égale | E18 : comparaison à exposition moyenne égale | IC de l'écart de CDaR contenant zéro | NP-06 | ⬜ proposée par la revue critique du 19/12/2026 |
| H54 | Un panier actions/obligations/or sous contrôle de volatilité domine le ciblage de volatilité sur un seul indice (CDaR, y compris 2022) | E19 : écarts appariés de CDaR et de Sharpe | IC contenant zéro | NP-09 | ⬜ proposée par la revue critique du 19/12/2026 |
| H55 | Une tendance lente (EWM 50–200) ajoutée au ciblage de volatilité réduit la CDaR (remplace P18) | E20 | CDaR pas réduite, ou coût en Sharpe hors crise supérieur au gain | NP-11 | ⬜ **remplacée par H55 v2** (dossier complet, NP-16) |
| H56 | Passer en rendement total avec cash rémunéré n'inverse aucune conclusion d'E04, E05, E09, E10 | E13 : mêmes écarts appariés recalculés (États-Unis : S&P 500 en rendement total, Nasdaq-100 cash seul) | Un seul des 18 contrôles change (verdict H9/H47, statut d'IC, rang H48) | NP-14 | ✅ non réfutée par [E13](../resultats/experiences/e13_rendement_total.md) (19/12/2026) : 0 changement sur 18 contrôles. États-Unis seulement ; Nasdaq-100 sans dividendes |
| H55 v2 | w = min(ciblage, tendance 200 j : 1 au-dessus de la moyenne exponentielle de 200 jours, 0,3 sinon) réduit la CDaR face au ciblage seul, gain concentré sur les épisodes lents | E20 : écart apparié de CDaR, dépendance hebdomadaire ; prédiction à réécrire avec Kim-Tse-Wald | IC contient zéro, ou gain sur les épisodes lents pas supérieur aux rapides | NP-16 | **non démontrée** ([E20](protocoles/E20_deux_vitesses.md), 21/12/2026) : +5,1 pt de CDaR, IC [−2,9 ; +9,6] (basique [+0,5 ; +13,1]) ; mécanisme non testable ; coût −1,0 %/an ; NP-35 : MDE 21 pt sur la réserve |
| H57 v2 | Sur les épisodes datés par Pagan-Sossounov, la part du drawdown évitée par le ciblage croît avec le choc de volatilité, plus que sous un modèle nul GARCH | E21 : Spearman choc × part évitée, nuls bootstrap stationnaire et GARCH (1 000 simulations) | Valeur observée sous le 95e centile du nul GARCH | NP-26 | **non démontrée** ([E21](protocoles/E21_choc_protection.md), 21/12/2026, génératif) : Spearman 0,29, au rang 63 % du nul GARCH ; puissance 27 %, donc pas réfutée |
| H58 v2 | Ciblage par volatilité baissière (Wang-Yan) : meilleure CDaR et durée sous l'eau que le ciblage standard | E22, paramètres repris de l'article, adaptés au quotidien | IC de l'écart de CDaR contient zéro | NP-27 | **non démontrée, effet inférieur à 8,6 pt** ([E22](protocoles/E22_variantes.md), 21/12/2026) : +2,4 pt de CDaR, IC [−1,3 ; +8,6] |
| H59 v2 | Ciblage conditionnel aux extrêmes (Bongaerts) : moins de CDaR et de rotation que le ciblage standard | E22, quintiles de la volatilité passée, version sans levier | IC de l'écart de CDaR contient zéro | NP-27 | **non démontrée, effet inférieur à 5,0 pt** ([E22](protocoles/E22_variantes.md), 21/12/2026) : −1,9 pt de CDaR ; rotation 0,74 contre 4,24 par an |
| H60 | Une carte construite sur marchés simulés prédit quelle défense (ciblage ou tendance lente) gagne sur chaque épisode réel | E23 : taux de bonnes prédictions, test binomial | Pas significativement au-dessus de 50 % ni de « toujours le ciblage » | NP-19 | ⬜ proposée par le dossier complet (20/12/2026) |
| H61 | L'outil E08 par dates ne voit pas une fuite de fuseau horaire ; une version horodatée la voit | E24 : cas M3 ajouté au corpus d'E08, 20 graines | La version par dates la voit, ou la version horodatée ne la voit pas | NP-21 | ✅ **démontrée** ([E24](protocoles/E24_fuseaux_outil.md), 21/12/2026) : outil par dates 0/60, horodaté 60/60, 0 fausse alerte |
| H62 | Moins de la moitié des stratégies de régime publiées avec du code battent 95 % de leurs placebos à exposition égale (CDaR) | E25 : échantillon défini d'avance, outil E08 puis placebo d'E12 | La moitié ou plus passe | NP-22 | ⬜ proposée par le dossier complet (20/12/2026) |
| H63 | Un sélecteur en ligne de la vitesse des pertes (ciblage ou tendance) bat le minimum simple de NP-16 | E26 : écart apparié de CDaR | IC contient zéro (réponse à D8 : idée d'origine abandonnée) | NP-25 | ⬜ proposée par le dossier complet (20/12/2026) |
| H64 | Sur le S&P 500, le timing du ciblage (rang face aux placebos) est meilleur quand le sentiment du mois précédent est élevé | E27 : indice Baker-Wurgler décalé d'un mois, moitiés fixées d'avance | Écart de rang non significatif | NP-29 | ⬜ proposée par le dossier complet (20/12/2026) |
| H65 | La formule de DEC-01 prédit, par épisode, la part de perte évitée par le ciblage mieux qu'une constante | E28 : R² hors échantillon > 0, erreur absolue, bootstrap sur clusters ; formule figée appliquée à 1926–1984 au test final | Ne fait pas mieux qu'une constante | DEC-01 | **non démontrée** ([E28](protocoles/E28_loi_protection.md), 21/12/2026, génératif) : R² hors échantillon −0,15, IC [−0,63 ; +0,25] ; la formule classe bien (rang 0,72, contrôle après coup) mais surestime la protection de 0,23 |
| H65 v2 | La loi v2 (v1 décalée du biais moyen d'entraînement, δ = 0,1121) prédit la part évitée par épisode mieux qu'une constante, sur les épisodes de la réserve (1885–1984) | Test final unique : R² hors échantillon et IC par grappes, contre la part moyenne des épisodes d'entraînement | IC du R² contenant zéro, ou erreur absolue pas plus basse | NP-43 | ⬜ loi figée le 21/12/2026 ; jamais évaluée sur 1990–2026 |
| H66 | Le timing explique une part non nulle du gain de drawdown de la gestion par la volatilité, sur une centaine de facteurs | E29 : placebo à exposition égale, 1985–2026 | IC de la part de timing médiane contient zéro | DEC-02 | ⬜ proposée par le dossier complet (20/12/2026) |
| H67 | L'effet de levier mesuré à l'entraînement prédit la valeur du timing du ciblage en test, actif par actif | E30 : 30 à 60 actifs, Spearman ρ_lev × rang placebo | IC contient zéro ou corrélation non négative | DEC-03 | ⬜ proposée par le dossier complet (20/12/2026) |
| H68 | L'empreinte d'un choc (exposant de décroissance sur 10 jours) prédit la demi-vie de la volatilité (a), puis améliore la réentrée (b) | E31, en deux étapes | (a) pas mieux qu'une constante ; (b) durée sous l'eau non réduite | DEC-04 | ⬜ proposée par le dossier complet (20/12/2026) |
| H69 | Les ventes synthétiques des fonds à volatilité cible précèdent un rebond, plus fort depuis 2010 | E32 : rendement t+2 à t+5 après les 2 % de jours aux plus fortes ventes | Rebond non significatif ou pas plus fort depuis 2010 | DEC-05 | ⬜ proposée par le dossier complet (20/12/2026) |
| H70 | Aligner les marchés par date plutôt que par heure de clôture gonfle le Sharpe de stratégies multi-marchés de plus de 0,1 | E33 : 5 stratégies types fixées d'avance | Écart médian ≤ 0,1 | DEC-06 | **contredite** en médiane ([E33](protocoles/E33_fuseaux_sharpe.md), 21/12/2026, entraînement) : −0,02, IC [−0,04 ; +0,01] ; mais meneur-suiveur +2,95 et momentum croisé −0,42 |
| H71 | Un e-processus de calibration alerte au moins 5 séances avant une règle d'arrêt sur drawdown, à fausses alertes égales | E34 : 8 marchés, épisodes datés | Délai médian < 5 séances | DEC-07 | ⬜ proposée par le dossier complet (20/12/2026) |
| H49 étendue | Le ciblage de volatilité figé réduit la CDaR face au buy & hold sur le marché américain quotidien 1885–1925 (paniques de 1893 et 1907, fermeture de 1914, 1920–1921) | Test final unique, avec H49 (R42, données de Schwert 1990, sous réserve de licence) | IC de l'écart de CDaR contenant zéro | NP-34 | ⬜ réserve gelée le 21/12/2026 ([structure](../resultats/donnees/reserve_schwert.md), aucune lecture) ; NP-35 : MDE 9,5 pt contre un effet plausible de 0,7 à 2 pt |
| H57 v3 | La relation choc de volatilité × part du drawdown évitée tient face à un nul GARCH symétrique, mais pas face à un nul GJR (l'effet de levier l'explique) | E21 : nuls GARCH et GJR ajustés sur l'entraînement | La relation dépasse aussi le nul GJR (l'effet de levier ne suffit pas), ou ne dépasse pas le nul GARCH | NP-41 | sans objet ([E21](protocoles/E21_choc_protection.md)) : la relation ne dépasse pas le nul GARCH |
| H66 v2 | Part de timing non nulle du gain de drawdown de la gestion par la volatilité, par modèle hiérarchique, face à un comparateur multifactoriel conditionnel | E29, 1985–2026 | IC de la part de timing contenant zéro | NP-42 | ⬜ proposée par la revue n°4 (dossier v2) |
| H72 | En moyenne sur 7 marchés (Nasdaq-100 retiré), le ciblage de volatilité a une CDaR meilleure que ses placebos à exposition égale (mêmes permutations de blocs de 60 jours pour tous les marchés) | E36 : p = part des 1 000 placebos conjoints où l'écart moyen ≤ 0 | p ≥ 0,05 (non démontrée, avec borne) ; p > 0,95 (contredite) | NP-31 | **non démontrée, effet inférieur à 10,6 pt de CDaR** ([E36](protocoles/E36_placebo_conjoint.md), 21/12/2026 : écart moyen +6,4 pt, p = 0,074 ; prédiction « démontrée » fausse, dispersion en test plus forte qu'à l'entraînement) |
| H73 | L'écart de CDaR (ciblage − buy & hold) du CAC 40 sur 2008–2026 tombe dans l'intervalle de prédiction à 90 % préenregistré, construit à partir des 8 marchés vus | Test final unique (méta-analyse à effets aléatoires HKSJ ou régression européenne fixée d'avance) | Le CAC 40 sort de l'intervalle | NP-33 | ⬜ proposée par la revue n°4 (dossier v2) |
| H74 | Fuite de connaissance chez les agents : une conception sur données étiquetées fait mieux qu'une conception sur données anonymisées et décalées, sur la période connue seulement | E37 | Pas de différence | NP-39 | ⬜ proposée par la revue n°4 (dossier v2) |
| H75 | L'outil anti-anticipation voit la fuite d'échelle de Moreira-Muir (cas M4) et rapporte sa gravité par métrique | E38 : cas M4 ajouté au corpus d'E08 | L'outil ne la voit pas | NP-40 | **non démontrée** ([E38](protocoles/E38_m4.md), 21/12/2026) : M4 vue 20/20 sans fausse alerte, mais la gravité n'est pas « nulle sur le Sharpe, non nulle sur le drawdown » : écarts dispersés dans les deux sens (drawdown de −11 à +12 pt) |

## Règle d'arrêt du projet (rappel du plan)

Si **H3 échoue** après le backtest complet (et a fortiori si **H8** ou **H9** échouent avant), on n'ajoute ni régimes ni paramètres. On met en production la référence simple (panier toujours actif + ciblage de volatilité). Les résultats négatifs sont alors documentés : ils ont autant de valeur pour le portfolio.
