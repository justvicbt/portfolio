# Sous le seuil

Le cadrage complet est dans `docs/cadrage.md` (local, non versionné) : le lire en entier avant d'agir.

## Règles

1. Ne jamais faire `git push` ni créer de pull request sans demande explicite de Victor. Pas de mention de Claude comme co-auteur.
2. **Le `.gitignore` du projet, avec `data/`, existe avant le premier fichier de données.** Celui de la racine ne couvre pas `data/`, et ces fichiers sont trop lourds pour GitHub.
3. Aucun fichier `HI-Medium` n'est ouvert avant que Victor ait accepté le protocole (phase 3).
4. Les scénarios ne lisent jamais l'étiquette `Is Laundering` ni le fichier `Patterns`. Un test le vérifie.
5. Aucun calcul daté du jour T n'utilise une ligne postérieure à T. Test : recalculer sur les données coupées à T et comparer.
6. Le mode de paiement n'entre dans aucun scénario (piège 2 du cadrage).
7. Aucun résultat sans son incertitude. Un intervalle qui contient zéro s'écrit « non démontré ».
8. Un échec se publie comme une réussite. Aucune condition n'est arrondie ni déplacée après lecture du résultat.
9. Code, tests, textes et noms en français, commentaires réduits au minimum, pas d'émojis. README à la première personne, selon `modele-projet/README.md`.
10. Partout où un chiffre s'affiche, le site dit que les données sont **simulées**. Il ne dit jamais « voilà ce qui se passe dans une vraie banque ».
11. S'arrêter à la fin de chaque phase.
