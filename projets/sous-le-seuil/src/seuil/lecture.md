<!-- Page générée par `python -m seuil lire`. Pour changer le texte, modifier src/seuil/lecture.md. -->
# Lecture du test final

> **Écrite après le test**, le 30 décembre 2026. La [page de résultats](README.md) reste telle qu'elle est sortie du calcul. Les données sont **simulées** (AMLworld, IBM).

## Les quatre verdicts et ma prédiction

Avant le test, j'avais écrit dans le [protocole](../protocole.md) : « Je m'attends à ce que C1, C2 et C4 soient remplies. C3 est la plus incertaine : le volume de dossiers peut bouger d'une banque à l'autre, même si la détection tient. »

| Condition | Ma prédiction | Mesuré | Verdict |
|---|---|---|---|
{verdicts}

Les quatre conditions sont remplies. Je doutais de C3 à tort : le volume n'a bougé que de {volume_1} et {volume_2} par rapport à HI-Small. La section sur la réserve principale explique pourquoi c'était plus facile que je ne le croyais.

## Ce que le réglage gagne, et ce qu'il perd

C4 ne regardait que FAN-IN. Voici tous les schémas, face à Compte de passage seul au même nombre de dossiers. Ces écarts n'ont pas de verdict.

| Schéma | Tentatives | Réglage | Compte de passage seul | Différence | Écart, intervalle à 95 % |
|---|---:|---:|---:|---:|---|
{schemas}

- **Gains démontrés :** {gains}. GATHER-SCATTER contient une collecte, c'est cohérent.
- **Pertes démontrées :** {pertes}. Au même nombre de dossiers, Compte de passage seul peut descendre sous 5 000 $. Il voit alors plus de ces chaînes, où l'argent passe d'un compte à l'autre.
- **Au total,** le réglage détecte {reseaux} réseaux au lieu de {reseaux_passage}, soit {ecart_reseaux}. Pour les seules tentatives complètes, l'écart est de {ecart_completes}.

Couvrir FAN-IN a donc un prix, et ce prix est payé sur d'autres schémas.

## La réserve principale : c'est la même banque en plus grand

HI-Medium a chaque jour quatre fois les transactions de HI-Small, à {ecart_max} % près au plus.

| Jour | HI-Small | HI-Medium | Rapport |
|---|---:|---:|---:|
{jours}

Il a aussi le même nombre de comptes exclus, {exclus}, dans chaque fenêtre. Ce sont même les {exclus} mêmes numéros de compte.

Les deux jeux sont bien des tirages différents : {identiques} transaction n'est commune aux deux, et seulement {communs} comptes sur {comptes_small} le sont, dont ces {exclus}-là. Kaggle a raison de les dire indépendants. Mais ils sortent du même simulateur, avec le même rythme jour par jour et une taille multipliée par quatre.

Le test montre donc que le réglage ne tenait pas au hasard des tirages de HI-Small. Il ne montre pas qu'il tiendrait dans une banque où les clients se comportent autrement. Pour C3 en particulier, cela rendait un volume stable très probable.

La fenêtre 2 porte sur des jours que HI-Small n'a pas, mais elle suit le même rythme de semaine.

## Combien de dossiers sont utiles ?

**Calculé après le test, sans verdict.** Un dossier est utile si une transaction de blanchiment fait partie de celles qui ont déclenché l'alerte. Toutes les transactions de blanchiment comptent ici, y compris celles qui n'appartiennent à aucune tentative listée.

| | HI-Small | HI-Medium, fenêtre 1 | HI-Medium, fenêtre 2 |
|---|---:|---:|---:|
{utiles}

Un compte signalé par deux scénarios compte dans les deux lignes, mais une seule fois dans la première.

- Un peu moins d'un dossier sur dix est utile. Les neuf autres sont le prix de la surveillance.
- Dispersion est le moins précis des trois. C'est aussi celui qui ouvre le moins de dossiers.
- Ce sont des comptages sur tout le jeu, sans intervalle. L'écart entre les colonnes donne une idée de ce qui bouge d'un tirage à l'autre.
