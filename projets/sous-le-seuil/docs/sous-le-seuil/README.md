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

À gauche, l'ancien critère. Avec 100 dossiers relus, il demande de baisser le seuil retenu de Compte de passage dans 88,4 à 93,4 % des cas selon la population, et dans 98,8 à 99,6 % avec 200. Plus on relit, plus il se trompe. À droite, la règle : plus on relit, mieux elle sépare le seuil retenu des seuils durcis.

Probabilité de trouver au moins un dossier utile, sur HI-Small :

| Scénario | Seuil | n = 25 | n = 50 | n = 100 | n = 200 | n = 400 |
|---|---|---:|---:|---:|---:|---:|
| Dispersion | 16 (retenu) | 72 % | 93 % | > 99 % | > 99 % | 100 % |
| Dispersion | 20 (durci de 1) | 70 % | 93 % | > 99 % | 100 % | 100 % |
| Collecte | 8 (retenu) | 69 % | 91 % | 99 % | > 99 % | > 99 % |
| Collecte | 10 (durci de 1) | 76 % | 95 % | > 99 % | > 99 % | > 99 % |
| Collecte | 12 (durci de 2) | 89 % | 99 % | > 99 % | > 99 % | 100 % |
| Collecte | 15 (durci de 3) | 96 % | > 99 % | > 99 % | 100 % | 100 % |
| Compte de passage | 5 000 $ (retenu) | 41 % | 66 % | 88 % | 99 % | > 99 % |
| Compte de passage | 10 000 $ (durci de 1) | 89 % | 99 % | > 99 % | > 99 % | 100 % |
| Compte de passage | 15 000 $ (durci de 2) | 99 % | > 99 % | > 99 % | 100 % | 100 % |
| Compte de passage | 20 000 $ (durci de 3) | > 99 % | > 99 % | > 99 % | 100 % | 100 % |

## Ce que donne la règle

Les colonnes « n = » donnent la probabilité de conclure « baisser » après n dossiers relus. « En relisant tout » donne la conclusion si on relisait la zone entière. Un astérisque signale que n dépasse la taille de la zone : on relit tout.

### HI-Small

| Scénario | Seuil | Dossiers ouverts | Part utile | Dossiers de la zone | Part utile | Limite de la règle | En relisant tout | n = 25 | n = 50 | n = 100 | n = 200 | n = 400 |
|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| Dispersion | 16 (retenu) | 217 | 3,7 % | 214 | 4,7 % | 1,8 % | baisser | 72 % | 93 % | 98 % | > 99 % | 100 %* |
| Dispersion | 20 (durci de 1) | 56 | 1,8 % | 161 | 4,3 % | 0,9 % | baisser | 70 % | 93 % | > 99 % | 100 %* | 100 %* |
| Collecte | 8 (retenu) | 2 471 | 8,6 % | 2 216 | 4,6 % | 4,3 % | baisser | 32 % | 41 % | 49 % | 58 % | 59 % |
| Collecte | 10 (durci de 1) | 1 744 | 9,9 % | 727 | 5,5 % | 4,9 % | baisser | 41 % | 53 % | 67 % | 70 % | 79 % |
| Collecte | 12 (durci de 2) | 1 391 | 10,2 % | 353 | 8,2 % | 5,1 % | baisser | 63 % | 81 % | 88 % | 99 % | 100 %* |
| Collecte | 15 (durci de 3) | 1 049 | 9,7 % | 342 | 11,7 % | 4,9 % | baisser | 82 % | 95 % | > 99 % | > 99 % | 100 %* |
| Compte de passage | 5 000 $ (retenu) | 2 897 | 10,9 % | 3 050 | 2,1 % | 5,5 % | **garder** | 10 % | 9 % | 2 % | < 1 % | < 1 % |
| Compte de passage | 10 000 $ (durci de 1) | 1 707 | 12,8 % | 1 190 | 8,3 % | 6,4 % | baisser | 63 % | 61 % | 75 % | 88 % | 96 % |
| Compte de passage | 15 000 $ (durci de 2) | 1 107 | 10,7 % | 600 | 16,5 % | 5,4 % | baisser | 94 % | 99 % | > 99 % | > 99 % | 100 % |
| Compte de passage | 20 000 $ (durci de 3) | 704 | 2,7 % | 403 | 24,6 % | 1,3 % | baisser | > 99 % | > 99 % | > 99 % | 100 % | 100 % |

### HI-Medium, fenêtre 1

| Scénario | Seuil | Dossiers ouverts | Part utile | Dossiers de la zone | Part utile | Limite de la règle | En relisant tout | n = 25 | n = 50 | n = 100 | n = 200 | n = 400 |
|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| Dispersion | 16 (retenu) | 962 | 3,8 % | 965 | 4,5 % | 1,9 % | baisser | 68 % | 90 % | 95 % | 99 % | > 99 % |
| Dispersion | 20 (durci de 1) | 281 | 3,6 % | 681 | 4,0 % | 1,8 % | baisser | 64 % | 88 % | 93 % | 98 % | > 99 % |
| Collecte | 8 (retenu) | 9 872 | 7,7 % | 8 612 | 5,0 % | 3,9 % | baisser | 72 % | 72 % | 75 % | 79 % | 86 % |
| Collecte | 10 (durci de 1) | 6 866 | 8,3 % | 3 006 | 6,4 % | 4,2 % | baisser | 48 % | 63 % | 78 % | 91 % | 98 % |
| Collecte | 12 (durci de 2) | 5 403 | 8,3 % | 1 463 | 8,2 % | 4,2 % | baisser | 62 % | 79 % | 93 % | 99 % | > 99 % |
| Collecte | 15 (durci de 3) | 4 000 | 7,6 % | 1 403 | 10,3 % | 3,8 % | baisser | 94 % | 97 % | > 99 % | > 99 % | > 99 % |
| Compte de passage | 5 000 $ (retenu) | 11 817 | 11,7 % | 12 611 | 2,5 % | 5,8 % | **garder** | 13 % | 13 % | 4 % | < 1 % | < 1 % |
| Compte de passage | 10 000 $ (durci de 1) | 6 868 | 13,0 % | 4 949 | 9,7 % | 6,5 % | baisser | 71 % | 73 % | 87 % | 93 % | 99 % |
| Compte de passage | 15 000 $ (durci de 2) | 4 461 | 11,1 % | 2 407 | 16,6 % | 5,6 % | baisser | 94 % | 99 % | > 99 % | > 99 % | > 99 % |
| Compte de passage | 20 000 $ (durci de 3) | 2 776 | 2,6 % | 1 685 | 25,0 % | 1,3 % | baisser | > 99 % | > 99 % | > 99 % | 100 % | 100 % |

### HI-Medium, fenêtre 2

| Scénario | Seuil | Dossiers ouverts | Part utile | Dossiers de la zone | Part utile | Limite de la règle | En relisant tout | n = 25 | n = 50 | n = 100 | n = 200 | n = 400 |
|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| Dispersion | 16 (retenu) | 618 | 6,0 % | 703 | 5,5 % | 3,0 % | baisser | 77 % | 78 % | 94 % | 98 % | > 99 % |
| Dispersion | 20 (durci de 1) | 158 | 4,4 % | 460 | 6,5 % | 2,2 % | baisser | 82 % | 86 % | 98 % | > 99 % | > 99 % |
| Collecte | 8 (retenu) | 9 667 | 9,1 % | 8 686 | 5,4 % | 4,5 % | baisser | 39 % | 51 % | 63 % | 65 % | 75 % |
| Collecte | 10 (durci de 1) | 6 715 | 10,1 % | 2 952 | 6,8 % | 5,0 % | baisser | 52 % | 68 % | 69 % | 82 % | 93 % |
| Collecte | 12 (durci de 2) | 5 341 | 9,6 % | 1 374 | 11,9 % | 4,8 % | baisser | 82 % | 95 % | > 99 % | > 99 % | > 99 % |
| Collecte | 15 (durci de 3) | 4 019 | 9,1 % | 1 322 | 11,0 % | 4,6 % | baisser | 78 % | 93 % | 99 % | > 99 % | > 99 % |
| Compte de passage | 5 000 $ (retenu) | 13 499 | 10,8 % | 13 565 | 2,7 % | 5,4 % | **garder** | 14 % | 15 % | 5 % | 2 % | < 1 % |
| Compte de passage | 10 000 $ (durci de 1) | 8 064 | 12,1 % | 5 435 | 8,6 % | 6,1 % | baisser | 65 % | 64 % | 77 % | 89 % | 97 % |
| Compte de passage | 15 000 $ (durci de 2) | 5 234 | 9,9 % | 2 830 | 16,1 % | 5,0 % | baisser | 93 % | 99 % | > 99 % | > 99 % | > 99 % |
| Compte de passage | 20 000 $ (durci de 3) | 3 328 | 2,5 % | 1 906 | 22,8 % | 1,2 % | baisser | > 99 % | > 99 % | > 99 % | 100 % | 100 % |

## Les deux jeux concluent-ils pareil ?

**En relisant toute la zone, oui :** sur les 10 cas, aucun ne change de conclusion d'un jeu à l'autre.

**Avec un échantillon, pas toujours.** Voici les cas où la conclusion la plus probable n'est pas la même partout (probabilité de conclure « baisser ») :

| Scénario | Seuil | Dossiers relus | HI-Small | HI-Medium, fenêtre 1 | HI-Medium, fenêtre 2 |
|---|---|---:|---:|---:|---:|
| Collecte | 8 (retenu) | 25 | 32 % | 72 % | 39 % |
| Collecte | 8 (retenu) | 50 | 41 % | 72 % | 51 % |
| Collecte | 8 (retenu) | 100 | 49 % | 75 % | 63 % |
| Collecte | 10 (durci de 1) | 25 | 41 % | 48 % | 52 % |

Ils concernent tous Collecte. Une partie de ces écarts vient des petits nombres : avec 25 dossiers, un seul dossier utile de plus ou de moins suffit à faire basculer la réponse. C'est aussi pourquoi une probabilité peut baisser un peu quand on relit davantage.

## Scénario par scénario

- **Compte de passage : la règle marche.** Au seuil retenu, elle dit de garder. Aux seuils durcis, elle dit de baisser. Avec 200 dossiers, elle ne se trompe au seuil retenu que dans 0,2 à 1,9 % des cas, et partout on a au moins 88 % de chances de conclure juste. Avec 100 dossiers, c'est 75 %. Avec 400, 96 %.
- **Collecte : on ne peut pas trancher au seuil retenu.** La part utile de la zone (4,6 à 5,4 %) est presque égale à la limite de la règle. Même avec 400 dossiers, on conclut « baisser » dans 58,5 à 85,9 % des cas selon la population.
- **Dispersion : la règle ne distingue rien.** Elle dit de baisser au seuil retenu comme au seuil durci. La part utile est à peu près la même au-dessus du seuil (3,7 à 6,0 %) et juste en dessous (4,5 à 5,5 %) : à ce niveau, payer plus de comptes ne rend pas un dossier plus suspect.

La règle dirait donc de baisser Collecte et Dispersion. Je ne le fais pas. Le réglage a été choisi pour un budget de dossiers, et baisser un seuil en ouvre davantage. Il est figé depuis le [protocole](../protocole.md), et c'est lui que le [test final](../test/README.md) a mesuré.

## Limites

- « La moitié de la part utile » est un choix, pas une norme. Une autre fraction donnerait d'autres réponses, surtout pour Collecte.
- « Conclure juste » veut dire conclure comme si on relisait toute la zone. Cela ne dit pas que baisser le seuil vaut son coût.
- Je suppose qu'un analyste reconnaît toujours un dossier utile. En vrai, il en manquerait.
- HI-Medium est la même banque simulée en plus grand ([lecture du test](../test/lecture.md)). Que les deux jeux concluent pareil est donc moins surprenant qu'il n'y paraît.
- Chaque scénario est étudié seul. Un compte de la zone peut déjà avoir un dossier ouvert par un autre scénario.

Les effectifs de tous les crans sont dans [releves.csv](releves.csv).

## En une phrase

**Relire 200 dossiers juste sous le seuil suffit pour Compte de passage, avec au moins 88 % de chances de conclure juste ; pour Collecte, même 400 ne suffisent pas, et pour Dispersion la règle ne sait pas reconnaître un bon seuil.**
