# E33 — Combien de Sharpe illusoire crée l'alignement par date entre fuseaux horaires ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 21/12/2026. Origine : dossier complet v2, DEC-06, tâche 4. **Période décidée par Victor le 21/12/2026 : entraînement 1990–2007 seulement** (la mesure porte sur la taille d'un biais, pas sur le choix d'une stratégie). **Statut : en attente de la validation finale de Victor. Rien ne sera lancé avant.**
- **Hypothèse testée** : **H70** ([registre](../hypotheses.md)) : *sur une famille de 5 stratégies multi-marchés fixées d'avance, l'écart de Sharpe entre un backtest aligné par date et le même backtest aligné par heure de clôture dépasse 0,1 en médiane.*
- **Papier** : P1 (outil et biais d'anticipation).

## Question
Un backtest quotidien multi-marchés range souvent les séries par date. Pour une décision prise à la clôture de Tokyo le jour t, il utilise alors la clôture de New York du même jour, connue environ 15 heures plus tard. Combien de Sharpe cette erreur fabrique-t-elle sur des stratégies types ?

## Ce qui est connu
- Les cotations non synchrones biaisent les corrélations entre marchés (Lo et MacKinlay 1990 ; Burns, Engle et Mezrich 1998, cités par le dossier, non relus en session).
- New York transmet une partie de ses mouvements à l'Asie le lendemain.
- Le dossier n'a trouvé aucune mesure de l'inflation de performance que cette erreur crée. Je ne l'ai pas vérifié au-delà de sa veille.

## Données
- **8 marchés**, entraînement **1990-01-01 → 2007-12-31** seulement (chaque série est coupée à la fin de l'entraînement dès le chargement), sur le calendrier commun : union des jours de cotation, rendement nul un jour de fermeture.
- **Heures de clôture** (heures locales actuelles, fuseaux `zoneinfo`, heure d'été comprise) :
  - New York 16 h (S&P 500, Nasdaq-100) ; Toronto 16 h (TSX) ;
  - Francfort 17 h 30 (DAX) ; Londres 16 h 30 (FTSE) ; Zurich 17 h 30 (SMI) ;
  - Tokyo 15 h (Nikkei) ; Hong Kong 16 h (Hang Seng).
- **Règle de disponibilité** (la même que `verifier_horodate`) : à la clôture du marché m le jour t, la valeur de la source s du jour t est connue si s a clôturé au plus tard à cet instant (UTC) ; sinon, on utilise celle de t − 1.
- **Réserves non chargées** : CAC 40, US 1926–1984.

## Stratégies (fixées ici, avant tout calcul)
Indicateurs calculés pour chaque marché, puis lus par chaque marché de décision par date ou par horodatage. Position décidée à la clôture de t, sans levier.

1. **S1, volatilité globale (0/1)** : investi si la moyenne sur les 8 marchés de la volatilité réalisée sur 20 jours est sous sa médiane cumulée (au moins 250 jours d'historique), sinon hors marché.
2. **S2, meneur-suiveur** : pour Nikkei, Hang Seng, DAX, FTSE et SMI, investi si le dernier rendement du S&P 500 est positif, sinon hors marché.
3. **S3, momentum croisé** : investi si le rendement du marché sur 20 jours est au moins égal à la médiane des 8 marchés.
4. **S4, ciblage par la volatilité mondiale** : min(1, σ*/σ̄), où σ̄ est la moyenne des volatilités exponentielles (span 20) des 8 marchés et σ* sa médiane cumulée (au moins 250 jours).
5. **S5, panier inverse de la volatilité** : poids de chaque marché proportionnel à 1/volatilité exponentielle, normalisé par la somme des 8 inverses connus à sa clôture.

Rendement de chaque stratégie : moyenne, à poids égaux, des rendements nets des marchés concernés (S2 : les 5 suiveurs ; S5 : le panier). Coût de 10 pb par unité de changement de position.

## Méthode
- **Principale** : position décidée en t et appliquée au rendement de **t + 1**, la convention des backtests publiés que l'erreur menace.
- **Secondaire** : t + 2, la convention du projet (D+1).
- Écart de chaque stratégie = Sharpe (par date) − Sharpe (horodaté). IC à 95 % par bootstrap à blocs **circulaires** de 20 jours (2 000 tirages, graine 20261222), avec les **mêmes jours** pour les deux versions et les 5 stratégies ; IC de l'écart médian à partir des mêmes répliques.

## Variantes et nombre d'essais
Entraînement seulement : **0 essai** ; compteur de tests +1 (H70). Budget : 125 inchangé.

## Métriques
- **Principale (une seule)** : l'**écart de Sharpe médian** sur les 5 stratégies (t + 1), avec son IC.
- **Secondaires** : écart de chaque stratégie et son IC ; mêmes mesures à t + 2.

## Puissance
Non calculée sur les données : ce serait lire le résultat. Sur données simulées (tests), la mesure voit un écart de S2 supérieur à 1 quand New York transmet 40 % de son rendement de la veille, et aucun écart sans transmission. L'IC de chaque écart sera étroit, car les deux versions ne diffèrent que par les lectures d'un jour.

## Critère de décision (fixé à l'avance)
- **H70 démontrée** si la borne basse de l'IC de l'écart médian dépasse 0,1.
- **Contredite** si sa borne haute est sous 0,1.
- **Non démontrée** sinon, avec l'intervalle.

## Prédiction
**H70 ne passera pas en médiane** : écart médian de 0 à 0,05, car trois stratégies sur cinq (S1, S4, S5) lisent des volatilités sur 20 jours, où un jour de plus change peu de chose. En revanche, **l'écart de S2 dépassera 0,5**, puisque le rendement américain du jour annonce celui de l'Asie et de l'Europe le lendemain. S3 restera petit (moins de 0,1).

**Conséquence écrite d'avance** : si la prédiction se vérifie, le papier dira que l'erreur de fuseau est grave pour les stratégies qui lisent le rendement du jour d'un autre marché, et négligeable pour celles qui lisent des volatilités lissées. Si H70 est démontrée, l'outil horodaté devient obligatoire pour tout backtest multi-marchés du projet. Le cas est ajouté au corpus de l'outil (E24) dans les deux cas.

## Tests écrits avant le lancement (données simulées)
- **Disponibilité** : Tokyo ne voit pas New York du jour, New York voit Tokyo, clôtures européennes simultanées, en hiver et en été.
- **Les 5 stratégies jugées par l'outil horodaté** (E24) : la version horodatée ne fuit pas, la version par dates fuit pour Tokyo.
- **Écart produit par une transmission simulée**, pas par du bruit (test du test) ; coûts et décalage ; règle de décision ; verrou ; coupure à l'entraînement.
- **Erreur trouvée avant le lancement** : ma première version fixait les seuils de S1 et S4 à la médiane sur **toute** la période. C'est une normalisation sur tout l'échantillon, donc une fuite, et l'outil horodaté l'a signalée. Remplacée par une médiane cumulée ; un test garde l'ancienne version comme cas fautif.

## Risques et biais connus
- **Stratégies définies par moi** à partir des familles nommées par le dossier, et fixées avant tout calcul. Une autre famille donnerait une autre médiane : c'est pourquoi les écarts par stratégie sont rapportés.
- **Heures de clôture actuelles** : les horaires historiques ne sont pas reconstitués (Xetra jusqu'à 20 h entre 1999 et 2003). L'ordre Asie < Europe < Amériques n'en dépend pas ; seul l'ordre entre places européennes pourrait changer.
- **Clôtures simultanées supposées connues** les unes des autres (FTSE et DAX).
- **Une seule période** de 18 ans ; aucune comparaison avec 2008–2026, par décision de Victor.

## Résultat
*(rempli après l'expérience)*

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*
