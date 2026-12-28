# Protocole de validation de la version 2

Écrit le 27 décembre 2026, avant tout téléchargement des saisons 2023 et 2024. Le moteur v2 est figé au commit `eec8b58`, ses paramètres au commit `7b63368`. **Rien de 2023 ni de 2024 n'est téléchargé tant que Victor n'a pas accepté ce texte.**

Le même jour, Victor a accepté le téléchargement et le contrôle des données, pas encore le lancement. Quatre points ont été ajoutés avant le téléchargement : la limite sur `stop_duration`, le repli sur `pit_duration`, la taille minimale et la couverture sans les VSC seules. Il a aussi décidé de laisser le défaut des VSC décrit plus bas.

Le 28 décembre 2026, après le [contrôle des données](controle_2023_2024.md) et avant le lancement, Victor a accepté de lancer la validation. Il a fait ajouter la partie sur Spa 2023 et la couverture attendue.

## La question

La [version 1](protocole.md) prévoit mieux que ses deux repères, mais ses intervalles à 80 % ne contiennent que 71 % des temps réels, et elle semble exagérer les gains. La version 2 corrige-t-elle ces défauts sur des courses qu'elle n'a jamais vues, sans prévoir moins bien ?

## Ce qui change

Trois changements, et pas un de plus. La version 1 reste disponible et ses résultats sont inchangés.

1. **La file derrière la safety car et le drapeau rouge.** Une voiture ne se cale que sur une voiture de son tour.
   - Entre deux voitures du même tour, elle se place en proportion des écarts à l'entrée.
   - Entre deux groupes séparés par un tour, elle rejoint celui de son propre tour.
   - Seule dans son tour, elle suit la tête avec son retard. Quand la direction de course autorise les retardataires à dépasser, elle roule à 1,03 fois un tour normal jusqu'à rejoindre la file.
   - Une voiture en train d'abandonner ne sert plus de repère.
2. **L'incertitude.** L'heure d'entrée dans la file est tirée au hasard, avec un écart-type de 5 s en course solide et 7,5 s en course fragile : la place et l'écart bougent ensemble. Sur une course fragile, toutes les autres incertitudes sont multipliées par 1,4 environ.
3. **Le dosage.** Les pentes et les niveaux de gomme de chaque course sont ramenés vers la moyenne des autres courses, d'autant plus qu'ils sont mal mesurés. Aucun coefficient ne corrige le gain final.

Les repères, le rythme de référence, le dépassement, l'air sale et le coût d'un arrêt sous neutralisation ne changent pas. Tau suit la même recette, recalculé avec les nouvelles pentes. Avec le vrai plan de pneus, la version 2 redonne exactement la course des 563 pilotes modifiables.

## Ce que j'ai déjà vu : 2025 et 2026

Chaque course est réglée sans elle, mais la forme des trois changements a été choisie en regardant ces deux saisons. Ce tableau montre un réglage, pas une validation. Horizon de 10 tours, 739 cas, intervalles à 95 %.

| Changements ajoutés un à un | Erreur moyenne | Écart avec la v1 | Couverture | Dosage, sans passage long |
|---|---|---|---|---|
| Version 1 | 7,60 s | | 71 % [67 ; 75] | 0,60 [0,40 ; 0,81] |
| 1. File avec tours de retard | 7,31 s | −0,29 s [−0,62 ; −0,05] | 72 % [67 ; 76] | 0,82 [0,69 ; 0,92] |
| 2. Et incertitude | 7,31 s | −0,29 s [−0,62 ; −0,04] | 74 % [71 ; 78] | 0,82 [0,69 ; 0,92] |
| 3. Et gommes ramenées | 7,23 s | −0,37 s [−0,75 ; −0,09] | 74 % [70 ; 78] | 0,87 [0,74 ; 0,99] |

Même sur les données de son réglage, la version 2 ne passerait pas tout : 74 % de couverture reste sous 75 %, et l'intervalle du dosage reste sous 1. Je n'attends donc pas un sans-faute.

**Un défaut connu, laissé tel quel.** Quand une VSC suit l'arrêt, le pilote reçoit le tour médian du plateau, alors que chaque voiture subit une durée de VSC différente. La couverture de ces 83 cas n'est que de 54 %, contre 78 % sans neutralisation. Ce défaut n'existe que dans le test, où les tours du pilote sont cachés : sur le site, son vrai tour sous VSC est connu. Le corriger serait un quatrième changement. C2 se juge donc avec lui.

## Les données

- Toutes les courses de 2023 et 2024 que donne OpenF1, chargées dans une **base à part**, `data/paddock_2023_2024.db`. Aucune analyse publiée ne bouge, et le programme de validation refuse toute autre saison.
- Mêmes règles d'éligibilité qu'en version 1 : course solide, fragile ou indisponible. Une perte aux stands manquante vient du même circuit, l'autre saison de cette base.
- Mêmes cas : tous les changements de pneus avec tour d'entrée et tour de sortie sous drapeau vert. Aucun cas n'est retiré à cause de son résultat.
- **Taille minimale : 400 cas à 10 tours et 25 courses.** En dessous, la validation n'est pas lancée sans en reparler avec Victor.
- **Durée dans la voie des stands.** Si `lane_duration` manque, elle est lue dans `pit_duration`, qui désigne la même chose : les deux sont égales sur tous les passages de 2025 et 2026. OpenF1 annonce la suppression de ce champ pour la fin de 2026. Sa présence est vérifiée dès le premier téléchargement, et les réponses brutes sont gardées dans `data/raw/`.

**Une limite connue avant de charger.** OpenF1 ne donne la durée d'immobilisation, `stop_duration`, qu'à partir d'Austin 2024. Avant, quand le peloton traverse la voie des stands derrière la safety car, la règle des pneus inconnus ne peut pas distinguer un arrêt d'un simple passage : elle suppose un simple passage. Un vrai arrêt absent des relais lui échappe alors, et le pilote garde de faux pneus. La règle ne change pas.
- En effaçant `stop_duration` des réponses de 2025 et 2026 puis en rejouant le chargement, elle laisse passer 31 tours, dans 2 courses : Melbourne 2025 (10) et Kuala Lumpur 2026 (21). En partant de la base, où les relais sont déjà réunis, le compte est de 61 tours dans 3 courses, avec Monaco 2026.
- Pour 2023 et 2024, le contrôle publie par course le nombre de passages concernés.

### Spa 2023, décidé avant le lancement

- La course est gardée, avec ses 34 cas, et compte dans tous les critères.
- **Limite connue.** Une averse ralentit la course aux tours 20 à 22, puis la piste est environ 2 s plus rapide qu'avant, jusqu'à l'arrivée. Le test cache les tours du pilote après l'arrêt : ce changement de rythme lui échappe. Pour 25 cas sur 34, les tours de référence ou les 10 tours prévus touchent les tours 19 à 25, soit jusqu'à 3 points de couverture. Ce défaut n'existe pas sur le site, où les vrais tours du pilote sont connus.
- Les résultats « sans Spa 2023 » sont publiés à côté, sans verdict, calculés depuis le fichier cas par cas.

### Le contrôle, avant tout calcul d'erreur

1. Libellés de la direction de course : chaque message de safety car, de VSC, de drapeau rouge et de retardataires est comparé à ceux que le code reconnaît. Les libellés ont déjà changé entre 2025 et 2026.
2. Fenêtres neutralisées de chaque course, comparées au nombre de messages.
3. Relais incohérents, pneus inconnus, passages aux stands sans relais, tours et heures manquants, classement recalculé contre classement officiel.
4. Test d'identité exact pour les deux versions. Il ne prévoit rien, il n'apprend donc rien sur le résultat.
5. Nombre de courses par niveau de confiance, et nombre de cas à 3 et 10 tours, avec le motif de chaque cas écarté.

Une correction ne peut toucher que la lecture des données, jamais le moteur. Chacune a son test, et 2025 et 2026 doivent rester identiques. Le contrôle et ses corrections sont commités avant le lancement.

## Ce que chaque version a le droit de savoir

| Élément | Source |
|---|---|
| Pentes, niveaux, tendance, bruit d'un tour, perte aux stands | la course testée, sans le pilote |
| Dépassement | 2025 et 2026, effet de saison de 2025, effet du circuit s'il est connu |
| Air sale, coût sous safety car et VSC | saison 2025 |
| Tau de chaque version | toutes les courses de 2025 et 2026, selon le niveau de confiance |
| Moyennes et dispersions des gommes, incertitudes de la file et des courses fragiles (v2) | toutes les courses de 2025 et 2026 |
| Rythme du pilote | ses 8 derniers tours normaux avant l'arrêt |
| Plan de pneus du pilote, course des rivaux | réels, comme en version 1 |

Les valeurs figées sont dans `results/parametres_2023_2024.csv` et dans la ligne « toutes » de `results/parametres_v2.csv`. Rien n'est réestimé sur 2023 et 2024, sauf ce que donne la course testée. Comme en version 1, une copie de la course est vidée de tout ce que le pilote a fait après la coupe, et un test le vérifie pour les deux versions.

## Les mesures et les critères

Les deux versions sont évaluées sur les mêmes cas, avec les mêmes repères et les mêmes tirages (1 001 par cas, mêmes graines qu'en version 1). La validation est lancée **une seule fois**. Verdict à 10 tours ; intervalles à 95 % par bootstrap de courses entières, 10 000 tirages.

**Les quatre conditions**, jugées pour chaque version avec les seuils de la version 1 :

| | Condition |
|---|---|
| C1 | Erreur absolue en secondes, moteur moins repère 1 : intervalle entièrement sous zéro |
| C2 | Entre 75 et 85 % des temps réels dans l'intervalle à 80 % |
| C3 | Erreur absolue en places, moteur moins repère 1 : borne haute d'au plus +0,1 place |
| C4 | Erreur absolue en secondes, moteur moins repère 2 : apport démontré sous zéro, non démontré si l'intervalle contient zéro, aucun gain affiché au-dessus |

**Le choix de la version.** Différence d'erreur absolue moyenne en secondes, v2 moins v1. Si sa borne haute à 95 % est d'au plus +0,1 s, le site prend la version 2. Sinon, il garde la version 1.

**L'affichage.** La version choisie affiche « 80 % » si C2 est remplie pour elle, sinon sa couverture mesurée. Si C1, C3 ou C4 manque, les conséquences sont celles du [protocole de la version 1](protocole.md).

**Le dosage.** Pente du gain observé sur le gain annoncé, mesurée comme en version 1 : tous les cas, puis par âge des pneus retirés. Puis une seconde fois sans les cas où un passage aux stands du pilote, entre le tour d'entrée et l'horizon, dure plus de 2 fois la médiane de la course. C'est cette seconde mesure qui décide : si son intervalle est entièrement sous 1 pour la version choisie, le site écrit que les gains annoncés sont exagérés.

OpenF1 oublie parfois un passage : à Melbourne en 2026, Stroll a un tour de 1 168 s sans aucun passage enregistré. Un tour sous drapeau vert ou jaune compte donc aussi comme passage long s'il dépasse le tour propre médian d'au moins 2 fois cette durée médiane.

**La couverture par situation**, publiée sans verdict : course solide ou fragile, avec ou sans neutralisation, et leurs croisements. VSC seule et safety car sont séparées. La couverture « sans les VSC seules » est publiée aussi : elle vaut 77 % [73 ; 80] pour la version 2 sur 2025 et 2026 (656 cas). C2 se juge sur tous les cas.

**La couverture attendue**, estimée avant le lancement : environ 76 % pour la version 2, hors effet de Spa 2023. C'est ce que donnent ses couvertures de 2025 et 2026 appliquées aux cas de 2023 et 2024 : 78 % pour les 781 cas sans neutralisation, 60 % pour les 38 cas de safety car ou de drapeau rouge, 54 % pour les 20 VSC seules.

## Règles d'exécution

1. Le code est écrit, testé sur une course fictive et commité avant le téléchargement. La commande est `python -m paddock rejeu valider-v2`.
2. Aucun changement du moteur, des paramètres ou des critères après le contrôle des données.
3. Résultats versionnés tels quels, avec un fichier cas par cas.
4. Une erreur dans le code de validation se corrige, se relance, et les deux résultats sont publiés. Un défaut du moteur se dit, il ne se corrige pas.
5. Après ce test, 2023 et 2024 ne seront plus des données neuves.

## Ce que ce test ne dira pas

- **Ce que vaut le moteur sous la réglementation 2026.** Ces saisons le valident pour les voitures d'avant 2026. Pour les nouvelles voitures, la confirmation viendra des courses de 2027.
- Si les rivaux auraient réagi. Ils gardent leur course réelle, qui dépend un peu de ce que le pilote a fait.
- Si la place à l'arrivée est juste : l'horizon s'arrête à 10 tours.
- Si les pourcentages de place sont des probabilités exactes : seule la place médiane est testée.
