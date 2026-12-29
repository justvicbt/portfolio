# Protocole du test final

**Statut : accepté le 30 décembre 2026.** Aucun fichier HI-Medium n'a été ouvert avant cette date.

## La question

J'ai réglé quatre scénarios de surveillance sur une banque simulée, HI-Small. Le réglage tient-il sur une autre, HI-Medium, qu'il n'a jamais vue ?

Les deux jeux viennent du même simulateur, AMLworld (IBM). Leur page Kaggle décrit les six jeux comme indépendants : « All of these datasets are independent » (version 8, lue le 30 décembre 2026). HI-Small n'est donc pas un morceau de HI-Medium.

## Ce que j'ai déjà vu

- **HI-Small a servi à tout** : décrire les schémas, écrire les scénarios, placer les crans, choisir le réglage. Aucun de ses chiffres ne compte comme preuve.
- **De HI-Medium, je connais les totaux annoncés par un projet tiers** (transactions, tentatives, comptes), et le nom et la taille des fichiers. Ce même projet rapporte que son volume d'alertes baisse nettement entre son réglage et HI-Medium. C'est une raison de plus de tester le volume (C3).
- **Les conditions ont changé avant ce protocole.** La première version demandait au réglage de battre le meilleur scénario seul. Au budget retenu, l'écart attendu (2,6 points) est au ras de ce que le test peut détecter. Cette comparaison est donc publiée sans verdict, et C4 porte sur la vraie raison du choix.

## Le réglage, figé

Budget de référence : 1 000 dossiers par jour. **Montant élevé désactivé, Dispersion à 16 destinataires, Collecte à 8 émetteurs, Compte de passage à 5 000 $.** Fenêtres glissantes de 96 heures. Le choix et sa raison sont dans [la page des scénarios](scenarios/README.md#le-réglage-retenu).

Les taux de change sont déduits des virements de HI-Medium du 1er au 4 septembre, puis figés pour les deux fenêtres.

## Les deux fenêtres

Chaque fenêtre est traitée comme HI-Small : 4 jours de chauffe, qui remplissent les fenêtres glissantes, puis 6 jours de mesure. Chacune a cinq jours ouvrés et un jour de week-end.

| | Chauffe | Mesure |
|---|---|---|
| Fenêtre 1 | du 1er au 4 septembre | du lundi 5 au samedi 10 |
| Fenêtre 2 | du 7 au 10 septembre | du dimanche 11 au vendredi 16 |

Pour chaque fenêtre, je recalcule sur ses dix jours seulement :
- **les comptes exclus** de Dispersion, Collecte et Compte de passage : 100 contreparties différentes ou plus pendant la chauffe ;
- **les réseaux** : les tentatives reliées, de proche en proche, par un compte commun.

Tout ce qui suit le 16 septembre est écarté.

## Ce que je compte

- **L'unité est un réseau dans une fenêtre.** Il est actif si une de ses tentatives a au moins une transaction pendant la mesure. Il est détecté si une de ses tentatives actives l'est.
- **Une tentative est détectée** si une de ses transactions fait partie de celles qui ont déclenché une alerte pendant la mesure.
- **Un réseau ou une tentative actifs dans les deux fenêtres** comptent une fois dans chacune.
- **Une tentative est tronquée** dans une fenêtre si une de ses transactions tombe hors des dix jours de cette fenêtre, avant ou après.
- **Un dossier** est un compte signalé au moins une fois pendant la mesure. Le volume est rapporté à 10 000 comptes actifs, c'est-à-dire ayant au moins un transfert avec un autre compte pendant la mesure.

**Au même nombre de dossiers.** Les deux comparaisons, comptes les plus actifs et Compte de passage seul, ouvrent dans chaque fenêtre exactement autant de dossiers que le réglage. Leur seuil est libre. En cas d'égalité entre comptes sur ce seuil, je mélange les deux seuils voisins dans la proportion qui donne ce nombre. L'activité d'un compte est son nombre de transactions pendant la mesure, et les comptes exclus restent dans ce classement. Si Compte de passage seul ne peut pas ouvrir autant de dossiers, il ouvre tous les siens.

## Les intervalles

Bootstrap apparié à 95 %, 2 000 tirages, graine 2022, bornes aux quantiles 2,5 % et 97,5 %. On tire avec remise des **réseaux reconstruits sur les 16 jours**, et chacun apporte ses unités des deux fenêtres. Un réseau présent dans les deux n'est donc pas compté comme deux cas indépendants. Les mêmes tirages servent à toutes les mesures.

## Les conditions

| | Condition | Remplie si |
|---|---|---|
| **C1, tenue** | Le réglage détecte presque autant de réseaux que prévu | la borne basse de la part de réseaux détectés dépasse 43,6 % |
| **C2, utilité** | Il détecte plus de réseaux que les comptes les plus actifs, au même nombre de dossiers | la borne basse de l'écart est au-dessus de 0 |
| **C3, volume** | Le nombre de dossiers tient d'une banque à l'autre | entre 110,0 et 183,3 dossiers pour 10 000 comptes actifs, dans chacune des deux fenêtres |
| **C4, couverture** | Il détecte plus de tentatives FAN-IN que Compte de passage seul, au même nombre de dossiers | la borne basse de l'écart est au-dessus de 0 |

- **C1 :** régler sur une moitié des réseaux de HI-Small et mesurer sur l'autre donne en moyenne 53,6 % à ce budget. J'accepte d'en perdre 10 points.
- **C3 :** la référence est 146,7 sur HI-Small, à ±25 %. C'est une valeur mesurée, sans intervalle.
- C1, C2 et C4 portent sur les deux fenêtres réunies.
- Chaque condition a son verdict. Il n'y a pas de verdict global, et aucune condition n'est arrondie.

## Ce que j'attends

Je m'attends à ce que C1, C2 et C4 soient remplies. C3 est la plus incertaine : le volume de dossiers peut bouger d'une banque à l'autre, même si la détection tient.

## Publié sans verdict

- l'écart avec Compte de passage seul, en réseaux ;
- les résultats par schéma, par fenêtre, et pour les tentatives complètes et tronquées ;
- la taille du plus gros réseau de chaque fenêtre, et s'il est vu ;
- la part du blanchiment hors tentative qui est vue, et ce qui part des comptes exclus.

Un écart dont l'intervalle contient zéro s'écrit « non démontré ».

## Le déroulement

1. J'accepte ce protocole : le statut en haut devient « accepté », et tout est figé par un commit.
2. `python -m seuil tester HI-Medium` refuse de démarrer si le protocole n'est pas accepté, si un fichier du projet n'est pas commité, ou si un résultat existe déjà.
3. Le fichier est chargé, puis comparé aux totaux annoncés : 31 898 238 transactions, 2 756 tentatives, 2 077 023 comptes actifs, et huit autres valeurs. **Au moindre écart, tout s'arrête avant le premier résultat.**
4. Le test tourne une seule fois. Rien ne s'affiche avant la fin.
5. La page de résultats est publiée telle quelle, échecs compris.

**Panne technique.** Un plantage, un manque de mémoire ou un fichier illisible se corrige sans regarder de résultat, et se consigne dans `docs/test/journal.md` : date, cause, correction, commit. Si une erreur de calcul est trouvée après la lecture des résultats, la première page reste publiée et la correction paraît à côté.

**Aucune condition ne change après l'acceptation.**

## Ce que ce test ne dira pas

- Les deux banques sortent du même simulateur. Un succès montre que le réglage tient d'une simulation à l'autre, pas qu'il marcherait dans une vraie banque.
- C4 ne regarde que FAN-IN. Sur HI-Small, au même nombre de dossiers, le réglage voit aussi moins de tentatives RANDOM que Compte de passage seul (15 contre 20). Le tableau par schéma montrera ce que cette couverture coûte.
- Les comptes exclus restent un angle mort : sur HI-Small, un tiers du blanchiment hors tentative en part.

## Ce qui a été vérifié avant

- **Répétition sur HI-Small** ([page](test/repetition.md)) : le code du test redonne les chiffres de la phase 2.
- **Essai à la taille réelle** : sur un fichier fictif de 31,9 millions de transactions et 2 756 tentatives, chargement en 19 secondes, test complet en 43 secondes, 9 Go de mémoire au plus.
- **Calcul direct** : sur un petit jeu tiré au hasard, les deux fenêtres donnent les mêmes dossiers, tentatives et réseaux qu'un second calcul écrit à part.
