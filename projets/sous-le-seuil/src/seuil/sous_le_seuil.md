<!-- Page générée par `python -m seuil sous-le-seuil`. Pour changer le texte, modifier src/seuil/sous_le_seuil.md. -->
# Sous le seuil : combien de dossiers relire ?

> **Les données sont simulées** (AMLworld, IBM). Ces chiffres ne valent pas pour une vraie banque.

Un scénario n'ouvre un dossier qu'au-dessus de son seuil. Pour savoir si le seuil est trop haut, une banque peut relire quelques comptes juste en dessous. Combien faut-il en relire pour s'en apercevoir ? Dans une vraie banque, on ne connaît jamais la bonne réponse. Ici, toutes les étiquettes sont connues, donc je peux la calculer.

## La règle, fixée d'avance

- **Un dossier est utile** si une transaction de blanchiment fait partie de celles qui ont déclenché l'alerte.
- **La zone** va du seuil au cran juste en dessous. On y relit n dossiers tirés au hasard.
- **On baisse le seuil** si la part utile de ces n dossiers dépasse la moitié de celle des dossiers déjà ouverts par ce scénario.

J'applique la règle aux trois scénarios actifs, d'abord au seuil retenu, puis au même seuil durci volontairement de 1, 2 et 3 crans. Un seuil durci est trop haut par construction, donc une bonne règle doit répondre « baisser ». Dispersion n'a qu'un cran plus strict que le sien : les durcissements de 2 et 3 crans n'existent pas.

La probabilité de conclure « baisser » est exacte (loi hypergéométrique). Il n'y a pas de simulation.

## Pourquoi pas « trouver au moins un blanchisseur » ?

C'était ma première idée. Elle ne marche pas : il y a du blanchiment sous tous les seuils. Il suffit de relire assez de dossiers pour en trouver un, que le seuil soit bon ou mauvais.

![Compte de passage : avec l'ancien critère, le seuil retenu finit à 100 % comme les seuils durcis ; avec la règle, il descend à 0 % et les seuils durcis montent](passage.png)

À gauche, l'ancien critère. Avec 100 dossiers relus, il demande de baisser le seuil retenu de Compte de passage dans {ancien_passage} des cas selon la population, et dans {ancien_passage_200} avec 200. Plus on relit, plus il se trompe. À droite, la règle : plus on relit, mieux elle sépare le seuil retenu des seuils durcis.

Probabilité de trouver au moins un dossier utile, sur HI-Small :

| Scénario | Seuil | {entete_n} |
|---|---|---:|---:|---:|---:|---:|
{anciens}

## Ce que donne la règle

Les colonnes « n = » donnent la probabilité de conclure « baisser » après n dossiers relus. « En relisant tout » donne la conclusion si on relisait la zone entière. Un astérisque signale que n dépasse la taille de la zone : on relit tout.

### HI-Small

{small}

### HI-Medium, fenêtre 1

{medium_1}

### HI-Medium, fenêtre 2

{medium_2}

## Les deux jeux concluent-ils pareil ?

**En relisant toute la zone, oui :** sur les {cas} cas, {entiers} de conclusion d'un jeu à l'autre.

**Avec un échantillon, pas toujours.** Voici les cas où la conclusion la plus probable n'est pas la même partout (probabilité de conclure « baisser ») :

| Scénario | Seuil | Dossiers relus | HI-Small | HI-Medium, fenêtre 1 | HI-Medium, fenêtre 2 |
|---|---|---:|---:|---:|---:|
{desaccords}

Ils concernent tous Collecte. Une partie de ces écarts vient des petits nombres : avec 25 dossiers, un seul dossier utile de plus ou de moins suffit à faire basculer la réponse. C'est aussi pourquoi une probabilité peut baisser un peu quand on relit davantage.

## Scénario par scénario

- **Compte de passage : la règle marche.** Au seuil retenu, elle dit de garder. Aux seuils durcis, elle dit de baisser. Avec 200 dossiers, elle ne se trompe au seuil retenu que dans {fausse_alerte} des cas, et partout on a au moins {passage_200} de chances de conclure juste. Avec 100 dossiers, c'est {passage_100}. Avec 400, {passage_400}.
- **Collecte : on ne peut pas trancher au seuil retenu.** La part utile de la zone ({collecte_zone}) est presque égale à la limite de la règle. Même avec 400 dossiers, on conclut « baisser » dans {collecte_400} des cas selon la population.
- **Dispersion : la règle ne distingue rien.** Elle dit de baisser au seuil retenu comme au seuil durci. La part utile est à peu près la même au-dessus du seuil ({dispersion_dessus}) et juste en dessous ({dispersion_zone}) : à ce niveau, payer plus de comptes ne rend pas un dossier plus suspect.

La règle dirait donc de baisser Collecte et Dispersion. Je ne le fais pas. Le réglage a été choisi pour un budget de dossiers, et baisser un seuil en ouvre davantage. Il est figé depuis le [protocole](../protocole.md), et c'est lui que le [test final](../test/README.md) a mesuré.

## Limites

- « La moitié de la part utile » est un choix, pas une norme. Une autre fraction donnerait d'autres réponses, surtout pour Collecte.
- « Conclure juste » veut dire conclure comme si on relisait toute la zone. Cela ne dit pas que baisser le seuil vaut son coût.
- Je suppose qu'un analyste reconnaît toujours un dossier utile. En vrai, il en manquerait.
- HI-Medium est la même banque simulée en plus grand ([lecture du test](../test/lecture.md)). Que les deux jeux concluent pareil est donc moins surprenant qu'il n'y paraît.
- Chaque scénario est étudié seul. Un compte de la zone peut déjà avoir un dossier ouvert par un autre scénario.

Les effectifs de tous les crans sont dans [releves.csv](releves.csv).

## En une phrase

**Relire 200 dossiers juste sous le seuil suffit pour Compte de passage, avec au moins {passage_200} de chances de conclure juste ; pour Collecte, même 400 ne suffisent pas, et pour Dispersion la règle ne sait pas reconnaître un bon seuil.**
