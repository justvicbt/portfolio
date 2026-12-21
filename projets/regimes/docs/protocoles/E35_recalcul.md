# E35 — Recalcul des intervalles publiés avec un bootstrap corrigé

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer le recalcul sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 21/12/2026. Origine : dossier complet v2, revue n°4 (FAI-24, FAI-25, FAI-32, NP-32), tâche 2a, acceptée dans son principe par Victor le 20/12/2026. **Statut : validé par Victor le 21/12/2026, avant tout lancement sur les données de test** (protocole commité tel quel en `1adadbe`, seule cette ligne a changé).
- **Hypothèse** : aucune nouvelle. Il s'agit de vérifier que les verdicts publiés ne dépendent pas d'un défaut de l'outil statistique.
- **Papier** : P1.

## Question
Le bootstrap à blocs fixes utilisé depuis E04 (débuts tirés dans [0, T − bloc)) ne tire jamais le dernier jour et sous-pondère les bords de la période. Vérifié sur simulation le 20/12/2026 (T = 4 200, 2 000 tirages) : avec des blocs de 250 jours, le 180e jour n'est tiré qu'à 75 % de la fréquence d'un jour du milieu, et le premier jour à 0,6 %. Or le test commence le 2 janvier 2008, et la faillite de Lehman tombe vers la 178e séance. De plus, pour une mesure de chemin (drawdown, CDaR), la distribution bootstrap n'est pas centrée sur l'estimation (FAI-25). Les intervalles publiés d'E04, E09, E10, E12 et E14 changent-ils de statut avec un bootstrap corrigé ?

## Ce qui est recalculé (0 nouvelle configuration)
Mêmes séries, mêmes comparaisons, mêmes tailles de blocs, mêmes nombres de tirages et mêmes graines que les résultats publiés, à 10 pb :
- **E04** (Nasdaq-100) et **E09** (4 marchés) : toutes les comparaisons publiées de `e04_ecarts.csv` et `e09_ecarts.csv` ;
- **E10** (8 marchés) : JM × vol − vol et JM D+1 − vol ;
- **E12** (8 marchés) : ciblage − exposition constante ;
- **E14** : écart moyen conjoint, blocs fixes de 60 (principal), 20, 120 et 250 jours (la version stationnaire était déjà circulaire et n'est pas recalculée).

Mesures : drawdown maximal (blocs de 250 jours) et Sharpe (blocs de 20, 60 et 120 jours) pour E04, E09 et E10 ; CDaR à 95 % (blocs de 250 jours) et Sharpe (20 jours) pour E12 ; CDaR à 95 % pour E14.

## Méthode
- **Garde-fou** : l'ancien schéma, relancé avec les mêmes graines, doit redonner chaque IC publié à 1e-12 près. Sinon, arrêt.
- **Correctif** : blocs fixes **circulaires** (Politis et Romano 1992) : débuts tirés dans [0, T), indices modulo T. `outils/puissance.indices_bootstrap`, testé le 20/12/2026 (fréquence de tirage uniforme, dernier jour tiré ; l'ancien schéma, gardé sous le nom `indices_bootstrap_ancien`, échoue à ce test).
- **Rapporté pour chaque IC** : bornes publiées, bornes circulaires, **centre bootstrap** (moyenne et médiane des répliques), **IC basique** (2 × estimation − quantiles), statut avant et après (« > 0 », « < 0 », « contient 0 »).
- **E14** : matrice de corrélation des répliques bootstrap par marché (blocs de 60 jours) et **n_eff de la statistique testée** (FAI-32), à la place du n_eff des rendements d'indices.

## Variantes et nombre d'essais
**0 essai** : aucune nouvelle configuration n'est évaluée, aucune nouvelle comparaison n'est faite. Le recalcul est quand même noté au journal, avec 0 essai et 0 test, et soumis à validation (règle du dossier v2 : tout recalcul sur données de test passe par un protocole).
**Budget** : compteur 124 → 124 ; reste 76 sur 200.

## Métriques
- **Principale (une seule)** : le **nombre d'IC dont le statut change** entre la version publiée et la version circulaire.
- **Secondaires** : écart entre estimation et centre bootstrap ; statut de l'IC basique ; n_eff des répliques d'E14.

## Puissance
Sans objet : E35 ne cherche aucun effet ; il contrôle l'outil.

## Critère de décision (fixé à l'avance)
- **Aucun statut ne change** : les verdicts publiés sont conservés ; le papier ajoute une phrase et les colonnes « centre bootstrap » et « IC basique ».
- **Au moins un statut change** : chaque changement est signalé dans le résultat, le registre et le papier (jamais « corrigé » en silence), et les verdicts concernés sont réécrits avec le schéma circulaire, qui devient la référence.
- Un IC basique qui contredit l'IC percentile est signalé, sans changer le verdict (l'IC percentile reste la règle préenregistrée des expériences d'origine).

## Prédiction
Aucun changement de statut pour les verdicts principaux (H9, H47, H48 par marché, H50). La version stationnaire d'E14, déjà circulaire, donnait le même verdict ; l'écart attendu sur les bornes est de quelques dixièmes de point. Un ou deux IC proches de zéro pourraient basculer (par exemple l'IC de Sharpe ciblage − buy & hold sur le Nasdaq-100, borne basse −0,017).

## Tests écrits avant le lancement (données simulées uniquement)
- Bootstrap circulaire : fréquence uniforme, dernier jour tiré ; l'ancien schéma sous-pondère les bords (test du test).
- Sharpe identique à `e00.ic_ecart_sharpe` ; IC basique = 2θ̂ − quantiles ; deux séries identiques donnent un écart nul.
- Garde-fou : une ligne dont l'ancien schéma ne redonne pas l'IC publié lève une erreur.
- Statuts et verrou de validation.

## Risques et biais connus
- Le recalcul touche des données déjà vues, sans rien choisir : aucun paramètre n'est réglé sur le résultat.
- L'IC d'une mesure de chemin reste indicatif même avec des blocs circulaires (FAI-25, FAI-26) ; E35 ne règle pas ce point, il le chiffre.

## Résultat
*Lancé le 21/12/2026 après validation ; détail dans [`resultats/experiences/e35_recalcul.md`](../../resultats/experiences/e35_recalcul.md).*

- **Principal : 10 statuts changent sur 336** (E04 : 2 ; E09 : 8 ; E10, E12, E14 : 0). Aucun ne porte une décision préenregistrée (H9, H17, H12 sont jugées sur le JM D+1 ; les changements touchent le HMM, les règles simples et la comparaison au buy & hold). **Aucun verdict d'hypothèse ne change.** Les intervalles décisionnels d'E10 (H47), E12 et E14 (H50) gardent leur statut ; E14 passe de [−3,3 ; +21,0] à [−2,4 ; +21,8].
- **Prédiction** : juste sur les verdicts ; fausse sur le nombre (« un ou deux » prévus, 10 observés, dans les deux sens).
- **Secondaires** : centre bootstrap décalé de l'estimation de 3,2 pt (drawdown) et 2,9 pt (CDaR) en médiane, 0,006 pour le Sharpe ; IC basique d'un autre statut dans 34 cas sur 336 ; n_eff de la statistique d'E14 ≈ 2,9 (corrélation des répliques 0,26), contre 1,4 pour les indices.
- **Imprécision antérieure trouvée** : la phrase d'E09 « aucune variante n'a un écart de Sharpe significatif contre le buy & hold » ne valait que pour « mieux » (le HMM sur le DAX et les règles 200 jours sur le FTSE font significativement moins bien dans les intervalles publiés). Annotée, comme la phrase d'E04 sur le JM contre le buy & hold.
- **Conséquence** (règle « au moins un statut change ») : changements signalés dans ce résultat, le registre, les comptes rendus d'E04 et E09 et le papier ; le schéma circulaire devient la référence.
- **Essais** : 0 (compteur 125 inchangé) ; tests : 0.

## Écarts au protocole
- **Tolérance du garde-fou relevée de 1e-12 à 1e-9**, avec l'accord de Victor le 21/12/2026, avant tout calcul d'intervalle circulaire. Au premier lancement, le garde-fou a arrêté le recalcul : l'ancien schéma redonnait les 336 intervalles publiés à 1,84e-12 près au pire ; 4 dépassaient 1e-12, tous du HMM progressif (E04 Nasdaq-100 et E09 S&P 500), dont la réestimation fait varier les derniers chiffres ; aucun ne dépassait 1e-9. Aucun intervalle corrigé n'avait été calculé ni lu.
