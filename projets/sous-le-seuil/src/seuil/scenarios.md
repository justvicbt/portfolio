<!-- Page générée par `python -m seuil regler`. Pour changer le texte, modifier src/seuil/scenarios.md. -->
# Quatre scénarios, et ce qu'ils coûtent

> **Les données sont simulées** (AMLworld, IBM). Un bon réglage ici ne prouve rien sur une vraie banque.

Un scénario de surveillance a un seuil. Plus il est bas, plus on voit de blanchiment, et plus on ouvre de dossiers. Je mesure ici les deux côtés pour quatre scénarios, seuls puis combinés, sur le jeu HI-Small. Le réglage que je retiens est [à la fin](#le-réglage-retenu).

Réponses courtes :

1. **Tout voir coûte trop cher.** Au plus permissif, les quatre scénarios ensemble détectent {tout_reseaux} réseaux sur {reseaux}, mais ouvrent {tout_jour} dossiers par jour. C'est {tout_part} % des comptes actifs.
2. **Compte de passage est le plus efficace des quatre** entre 200 et 2 000 dossiers par jour. Au-delà, c'est Collecte.
3. **Combiner n'apporte un avantage net qu'à partir de 3 000 dossiers par jour.** À 200, 300 et 500, la meilleure combinaison est Compte de passage tout seul.

![Part des réseaux détectés selon le nombre de dossiers ouverts par jour, pour chaque scénario seul, la meilleure combinaison et les comptes les plus actifs](courbe.png)

## Les règles du jeu

- **Un dossier** est un compte signalé au moins une fois entre le 5 et le 10 septembre, quel que soit le nombre d'alertes. Je divise par six pour obtenir des dossiers par jour.
- **Un réseau** est un groupe de tentatives reliées par des comptes communs ([pourquoi](../schemas/README.md#4-les-tentatives-sont-elles-indépendantes-)). Il est détecté si une de ses tentatives l'est. Il y en a {reseaux} actifs dans la fenêtre, pour {tentatives} tentatives. Le plus gros en compte {gros}.
- **Une tentative est détectée** si une de ses transactions fait partie de celles qui ont déclenché l'alerte. Une alerte sur le bon compte pour une autre raison ne compte pas.
- **Tentatives complètes et tronquées** sont comptées à part. Les {tronquees} tronquées continuent après le 10 septembre, donc je n'en vois qu'une partie. Les {completes} autres sont complètes.

| Scénario | Se déclenche quand | Seuil réglable |
|---|---|---|
| Montant élevé | un compte envoie une grosse somme en une fois | montant |
| Dispersion | un compte paie beaucoup de comptes différents en 96 heures | nombre de destinataires |
| Collecte | un compte est payé par beaucoup de comptes différents en 96 heures | nombre d'émetteurs |
| Compte de passage | un compte reçoit une somme et en renvoie une égale à 5 % près dans les 96 heures | cette somme |

Chaque seuil a 12 crans, plus « désactivé ». Je les ai espacés pour que le nombre de dossiers baisse régulièrement d'un cran à l'autre. J'ai resserré ceux de Compte de passage après une première lecture des résultats, car l'écart entre 10 000 $ et 20 000 $ était trop grand.

| Scénario | Crans, du plus permissif au plus strict |
|---|---|
{crans}

**Comptes exclus.** {exclus} comptes ont eu 100 contreparties ou plus du 1er au 4 septembre. Ils déclencheraient Dispersion, Collecte et Compte de passage en permanence, donc je les en retire. Cela ne touche aucune tentative ({exclus_tentatives}), mais {hors_exclus} des {hors} transactions de blanchiment hors tentative de la fenêtre ({part_exclus} %) partent de ces comptes. C'est un vrai angle mort.

## Le plafond de chaque scénario

Ce que chacun voit à son cran le plus permissif, et ce que ça coûte.

| Scénario | Cran 1 | Dossiers par jour | Pour 10 000 comptes actifs | Réseaux (sur {reseaux}) | Part, intervalle à 95 % | Tentatives complètes (sur {completes}) | Tronquées (sur {tronquees}) | Hors tentative (sur {hors}) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{plafonds}

- Montant élevé voit peu de réseaux tant que son seuil dépasse 20 000 $, puis sa courbe monte presque à la verticale. Les sommes blanchies par le simulateur sont surtout en dessous. À 20 000 $, il ouvre déjà près de 6 000 dossiers par jour.
- Compte de passage a le plafond le plus bas, mais il l'atteint avec trois à quatre fois moins de dossiers que les autres.
- Le blanchiment hors tentative est surtout vu par Collecte.

## La courbe

Pour chaque budget, la combinaison qui détecte le plus de réseaux parmi les 28 561 possibles. À égalité, celle qui ouvre le moins de dossiers. Un tiret veut dire « désactivé ».

| Budget (dossiers par jour) | Montant élevé | Dispersion | Collecte | Compte de passage | Dossiers par jour | Pour 10 000 comptes | Réseaux | Tentatives complètes | Tronquées | Plus gros réseau vu |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
{courbe}

Le nombre de comptes actifs est de {comptes}. Tous les points de la courbe sont dans [courbe.csv](courbe.csv).

- Montant élevé est désactivé à tous ces budgets : les autres font mieux pour le même prix.
- Dans la figure, le seuil d'un scénario seul est libre, alors que la combinaison ne peut utiliser que ses crans. C'est pourquoi Compte de passage passe parfois au-dessus d'elle entre 120 et 480 dossiers par jour.

## Par schéma

Tentatives détectées par la meilleure combinaison, selon le budget en dossiers par jour.

| Schéma | Tentatives actives | {entete_schemas} |
|---|---:|---:|---:|---:|---:|---:|
{schemas}

Compte de passage voit bien les schémas où l'argent traverse un compte : STACK, SCATTER-GATHER, GATHER-SCATTER, CYCLE. Il est presque aveugle à FAN-IN et FAN-OUT, où rien ne ressort. C'est l'ajout de Collecte qui fait apparaître FAN-IN.

## Le surapprentissage

Choisir le meilleur de 28 561 réglages flatte forcément le résultat. Pour mesurer de combien, je règle sur une moitié des réseaux tirée au hasard, je mesure sur l'autre, et je recommence {tirages} fois.

Je compare aussi à deux repères qui ouvrent exactement le même nombre de dossiers. Le repère 1 est le meilleur scénario seul. Le repère 2 prend les comptes qui font le plus de transactions. Entre crochets, l'étendue qui contient 95 % des tirages.

| Budget | Sur la moitié réglée | Sur l'autre moitié | Repère 1 (tous réseaux) | Écart au repère 1, en points | Écart au repère 2, en points |
|---:|---:|---:|---|---:|---:|
{surapprentissage}

- La perte entre les deux moitiés reste sous 4 points. Quatre seuils ne suffisent pas à apprendre par cœur {reseaux} réseaux.
- Face au repère 1, l'avantage de la combinaison est nul ou non démontré jusqu'à 2 000 dossiers par jour, sauf à 50. Il devient net à 3 000.
- Face au repère 2, l'avantage est net à partir de 200 dossiers par jour.

## Le plus petit écart détectable

Le test final comparera le réglage aux deux repères. Voici le plus petit écart qu'il pourrait établir 8 fois sur 10, en points de réseaux détectés. Je ne connais pas le nombre de réseaux du jeu de test, que je n'ai pas ouvert. Je donne donc deux cas : autant qu'ici ({reseaux}), ou environ {projection} si les réseaux augmentent comme le nombre de tentatives annoncé.

| Budget | Repère 1 : écart attendu | détectable avec {reseaux} | détectable avec {projection} | Repère 2 : écart attendu | détectable avec {reseaux} | détectable avec {projection} |
|---:|---:|---:|---:|---:|---:|---:|
{ecarts}

L'écart attendu est celui de la moitié non réglée, pas celui du réglage.

- **Face au repère 2, le test devrait conclure** dès 200 dossiers par jour, dans les deux cas.
- **Face au repère 1, tout dépend du budget.** À 200, 300 et 500, la combinaison et le repère 1 sont le même réglage : l'écart vaut zéro, quelle que soit la taille du test. À 1 000, l'écart attendu est au ras de ce qui est détectable avec {projection} réseaux. À partir de 1 500, il est au-dessus. Avec seulement {reseaux} réseaux, il faudrait aller jusqu'à 3 000.
- **À 50 et 100, le test pourrait conclure** avec {projection} réseaux, mais le réglage ne voit que 7 à 10 % des réseaux.

## Le réglage retenu

**1 000 dossiers par jour**, avec Montant élevé désactivé, Dispersion à 16 destinataires, Collecte à 8 émetteurs et Compte de passage à 5 000 $. Il ouvre en fait {fige_jour} dossiers par jour, soit {fige_10_000} pour 10 000 comptes actifs sur la fenêtre.

À 500, Compte de passage seul ne voit que {fan_in_passage} tentatives FAN-IN sur {fan_in}. Le réglage retenu en voit {fan_in_fige}. J'accepte presque deux fois plus de dossiers ({fige_jour} par jour au lieu de {passage_jour}) pour couvrir ce schéma. En réseaux, le gain est plus modeste : {fige_reseaux} au lieu de {passage_reseaux}.

C'est la couverture de FAN-IN qui justifie ce choix, pas le gain en réseaux : à nombre de dossiers égal, l'avantage en réseaux sur Compte de passage seul n'est pas démontré à ce budget. Le réglage est figé à partir d'ici.

## Limites

- Les résultats de la courbe sont mesurés sur les réseaux qui ont servi à la régler. Seul le test final, sur une autre simulation, comptera.
- Le bon score de Compte de passage vient en partie du simulateur, qui fait suivre presque la même somme d'un compte à l'autre. Un vrai blanchisseur peut fractionner ou attendre plus de 96 heures.
- L'étendue des tirages montre la variation entre moitiés de HI-Small. Ce n'est pas l'incertitude sur une autre banque.
- Les intervalles des plafonds supposent des réseaux indépendants. Ils ne partagent aucun compte, mais ils sortent tous du même simulateur.
- Les seuils ne sont pas des seuils réglementaires, et un dossier n'est pas une déclaration de soupçon.

## Refaire la page

```bash
python -m seuil charger
python -m seuil regler
```

Les tests vérifient que les scénarios donnent les mêmes alertes sans les étiquettes ni le mode de paiement, que couper les données à une date ne change aucune alerte antérieure, et que des réglages tirés au hasard donnent les mêmes effectifs qu'un calcul direct.

Données : AMLworld, jeu HI-Small, IBM ([Kaggle](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml)), sous licence CDLA-Sharing-1.0.
