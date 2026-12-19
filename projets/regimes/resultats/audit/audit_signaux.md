# Audit de la chaîne de signaux du projet avec l'outil d'E08

Code : [`experiences/audit_signaux.py`](../../experiences/audit_signaux.py) · Données brutes : [`audit_signaux.csv`](audit_signaux.csv) (une ligne par paquet de 20 dates) · Outil : [`outils/anticipation.py`](../../outils/anticipation.py), validé par [E08](../experiences/e08_harnais.md)

## Question

La chaîne qui a produit les chiffres d'E04 et d'E09 utilise-t-elle des données postérieures à T ? Jusqu'ici, nos tests de troncature ne regardaient que 4 dates (E00) ou une date sur 7 (E04). E08 a montré que ce genre d'échantillon peut rater un décodage d'un bloc.

## Méthode

- **Chaîne auditée** : `e09_replication.poids`, sans modification. Elle couvre l'ajustement du HMM et du JM sur l'entraînement, le filtre avant, `predict_online`, la règle 200 jours, la règle 200 jours + volatilité, le ciblage de volatilité et les 2 variantes B d'E00. On y ajoute le **rendement net** de chaque variante (`appliquer` avec le délai D+1, puis `rendements` à 10 pb). Cela fait 18 colonnes, des prix au rendement du jour.
- **Données** : marché **simulé** à deux régimes, du 1990-01-01 au 2010-04-23. L'entraînement couvre 1990–2007, comme dans le projet, et le « test » simulé va de 2008 à 2010. Aucune donnée réelle n'est utilisée et aucune performance n'est interprétée : 0 essai au journal.
- **Outil** : version durcie, sur **toutes les 604 dates** du test simulé. À chaque date : troncature, puis 4 perturbations du futur (rééchantillonnage, signe inversé, amplitude ×5, prix constant). L'outil compare les 18 colonnes une à une.
- **Prédiction écrite avant le lancement** (dans le code) : seules les 2 variantes B et leurs 2 rendements fuient.

## Résultat

| Colonnes | Dates fautives | Verdict |
|---|---|---|
| 7 poids honnêtes (règle 200 j, règle 200 j + vol, ciblage de vol, JM D+1, HMM D+1, HMM progressif, JM × vol) | 0 sur 604 | aucune fuite vue |
| Leurs 7 rendements nets | 0 sur 604 | aucune fuite vue |
| Poids et rendement « B · HMM Viterbi sur le test » | fuite | **signalée** |
| Poids et rendement « B · JM predict() sur le test » | fuite | **signalée** |

- Les 4 colonnes B sont signalées à **148 dates sur 604** (24 %). Aucun essai en erreur.
- **La prédiction est confirmée.** Aucune autre colonne n'a fui.
- **Les fuites sont groupées dans le temps** : 14 paquets de 20 dates sur 31 n'en contiennent aucune. Elles se concentrent autour des changements de régime (début 2008, automne 2008, printemps 2009, début 2010). C'est le mécanisme M1 vu dans E08.
- Le Viterbi du HMM est signalé sur moins de paquets que le `predict()` du JM (6 paquets contre 14 pour les poids). L'outil ne donne pas le nombre de dates par colonne : c'est une limite de son rapport.

## Ce que ça change

- Les chiffres honnêtes d'E04 et d'E09 (D+1, ciblage de volatilité, règles) reposent sur une chaîne où **aucune fuite n'a été vue**, à aucune date du test simulé, ni par la troncature ni par 4 perturbations du futur.
- Les tests pytest ont été durcis en conséquence : 30 dates régulières pour la chaîne d'E00 et 500 dates pour la chaîne d'E04 jusqu'au rendement net. Chacun a son test du test (décodage d'un bloc, versions fautives d'E04). L'audit couvre toutes les dates, ce que pytest ne peut pas faire en un temps raisonnable (le filtre HMM est une boucle Python).

## Limites

- **Un silence ne prouve rien.** L'outil ne teste que ces perturbations, sur ce marché simulé. Une fuite qui ne se déclencherait que sur des données réelles (par exemple un trou de cotation) n'est pas couverte.
- **Un seul marché simulé, une seule graine.** La chaîne est déterministe, mais le marché simulé ne ressemble pas à tous les marchés réels.
- **Seules `ret` et `close` sont perturbées**, ce qui couvre toutes les entrées de cette chaîne.
- **La date de fin du test est un paramètre** (`fin_test`) et n'est pas perturbée. Elle ne fait que couper la période de test, sans servir à normaliser quoi que ce soit (lu dans `signaux_honnetes`).
- **Les placebos d'E03 et les bootstraps ne sont pas audités** : ce ne sont pas des signaux, et ils ne décident d'aucune position à la date T.
