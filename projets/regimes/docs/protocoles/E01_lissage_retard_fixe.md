# E01 — Lissage à retard fixe

- **Hypothèse** : H14 · **Piste** : P1 · **Statut** : brouillon, à figer avant lancement

## Question
Décider avec la meilleure estimation du régime d'il y a k jours (lissée avec les données jusqu'à aujourd'hui) fait-il mieux que décider avec le filtre ?

## Hypothèse et prédiction
E00 montre qu'un délai de 1 à 5 jours ne coûte rien de mesurable. Le lissage à retard k utilise ce délai pour mieux estimer le régime. Prédiction : 25 % de fausses bascules en moins pour k = 3 à 5, et un Sharpe au moins égal à celui du filtre.

## Données
Identiques à E00 : Nasdaq-100, entraînement 1990–2007, test 2008–2024. Puis réplication sur 2 autres marchés (voir H12), seulement si le résultat est positif.

## Méthode
- Variables et modèles d'E00, sans changement.
- **HMM** : lissage à retard fixe = probabilités avant-arrière calculées sur la fenêtre [0, t] puis lues au point t−k. Pour l'efficacité, on peut faire une récurrence avant classique et une passe arrière de longueur k à chaque t.
- **Jump model** : `predict()` sur X[: t+1], lu en t−k (coûteux : à faire sur une grille de dates, ou en réécrivant la programmation dynamique de façon incrémentale).
- Position décidée en t = régime estimé pour t−k. Rendement gagné en t+1, coûts de 10 pb.
- Comparaisons appariées : lissage(k) contre filtre retardé de k jours, et lissage(k) contre filtre sans retard.

## Variantes et nombre d'essais
2 modèles × k ∈ {1, 2, 3, 5} = 8 variantes (+8 au journal).

## Métriques
- **Principale** : nombre de fausses bascules par an (une bascule annulée dans les 10 jours).
- Secondaires : Sharpe net, drawdown maximal, écarts appariés et leurs IC.

## Critère de décision
- **Non réfutée** si, pour au moins un k fixé d'avance (k = 3), les fausses bascules baissent de 25 % **et** l'écart de Sharpe contre le filtre sans retard a un IC qui ne passe pas sous −0,05.
- **Réfutée** si les fausses bascules ne baissent pas de 25 % pour tout k.
- **Non concluant** sinon.

## Risques et biais connus
- Choisir k après coup : k = 3 est fixé ici comme valeur principale.
- Le test de troncature doit passer (le lissage à retard ne doit utiliser que les données jusqu'à t) : ajouter un test dans `tests/`.

## Résultat
*(à remplir)*
