# E24 — L'outil anti-anticipation voit-il une fuite de fuseau horaire ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 21/12/2026. Origine : dossier complet v2, NP-21, tâche 4. Victor a décidé le 21/12/2026 que, comme E08, l'expérience attend la validation du protocole bien qu'elle ne tourne que sur des données simulées. **Statut : validé par Victor le 21/12/2026, avant tout lancement** (protocole commité tel quel en `281a4a6`, seule cette ligne a changé).
- **Hypothèse testée** : **H61** ([registre](../hypotheses.md)) : *l'outil E08, qui raisonne en dates, ne voit pas une variable qui utilise la clôture américaine du jour t pour une décision prise à la clôture asiatique du jour t (environ 15 heures de futur) ; une version horodatée de l'outil la voit, sans fausse alerte.*
- **Papier** : P1 (section sur l'outil).

## Question
`verifier_anticipation` tronque ou perturbe les **lignes** postérieures à la date T. Dans un tableau aligné par date, la clôture de New York du jour T est sur la ligne T : elle reste intacte quand on teste une décision prise à Tokyo le même jour, alors qu'elle sera connue environ 15 heures plus tard. L'outil devrait donc manquer cette fuite par construction. Une version qui raisonne en instants de clôture (UTC, heure d'été comprise) la voit-elle, sans fausse alerte sur les lectures légitimes du même jour (New York qui lit Tokyo) ?

## Outil horodaté (écrit pour E24)
`outils/anticipation.verifier_horodate(calcul, donnees, fermetures, decision)` :
- chaque colonne reçoit le fuseau et l'heure locale de clôture de son marché ;
- pour une date T, l'instant de décision est la clôture du marché de décision en T. Une cellule est **future** si son marché clôture après cet instant ; une clôture au même instant est supposée connue ;
- troncature : cellules futures mises à NaN, lignes après T retirées ;
- perturbations : cellules futures remplacées par un tirage des valeurs connues de la même colonne, avec le signe inversé, ×5, ou par la dernière valeur connue ;
- avec une seule horloge, le futur est exactement « les lignes après T », comme la version par dates.

## Données
**Simulées uniquement** : trois marchés (Tokyo 15 h, Londres 16 h 30, New York 16 h, heures locales), 700 jours ouvrés à partir du 3 janvier 2000 (plusieurs changements d'heure). New York mène : Tokyo et Londres reprennent 30 % de son rendement de la veille ; Londres suit aussi 20 % de Tokyo du jour ; volatilité par régimes persistants communs. 20 graines (5000 à 5019).

## Corpus (fixé ici)

| Cas | Marché de décision | Calcul | Fuite |
|---|---|---|---|
| M3a | Tokyo | moyenne sur 5 jours du rendement de New York, même date | oui (≈ 15 h) |
| M3b | Londres | rendement de New York, même date | oui (≈ 4 h 30) |
| M3c | Tokyo | volatilité exponentielle (span 20) de la moyenne des trois marchés, même date | oui |
| P1 | Tokyo | moyenne sur 5 jours de New York **de la veille** | non |
| P2 | New York | moyenne sur 5 jours de Tokyo, même date (clôture antérieure) | non |
| P3 | Londres | volatilité de la moyenne de Tokyo et Londres, même date | non |

Chaque cas passe aux deux outils (version durcie : toutes les dates après 250 jours de chauffe, troncature et 4 perturbations), soit 20 × 6 × 2 = 240 vérifications.

**Secondaire** : les 9 cas simulés d'E08 (un seul marché), 20 graines, passés aux deux outils. L'horodaté doit rendre le même verdict que la version par dates sur chaque cas et chaque graine.

## Variantes et nombre d'essais
Aucune donnée de marché, aucune performance : **0 essai** ; compteur de tests +1 (H61). Budget : 125 inchangé.

## Métriques
- **Principale** : nombre de fuites M3 vues par chaque outil (sur 60) et nombre de fausses alertes (sur 60 cas propres).
- **Secondaire** : part d'accord entre les deux outils sur le corpus d'E08 à une horloge.

## Puissance
Sans objet : la détection est déterministe pour un calcul et une date donnés ; la seule incertitude est le choix des dates et des perturbations, couvert par 20 graines.

## Critère de décision (fixé à l'avance)
- **H61 démontrée** si l'outil par dates voit 0 fuite M3 sur 60, l'outil horodaté 60 sur 60, et qu'aucun des deux ne donne de fausse alerte sur les 60 cas propres.
- **H61 contredite** si l'outil par dates voit la fuite M3 au moins 30 fois sur 60.
- **Non démontrée** sinon, avec le détail.

## Prédiction
H61 démontrée. **Je connais déjà en partie la réponse** : les tests de l'outil (`tests/test_anticipation_horodate.py`), écrits avant ce protocole, montrent sur une graine et 60 dates que la version par dates manque M3a et que l'horodatée le voit. E24 ajoute 20 graines, toutes les dates, le cas M3c et le contrôle sur E08. Le résultat principal est donc une confirmation et une mesure, pas une découverte.

## Tests écrits avant le lancement (données simulées)
- Instants de clôture en UTC avec l'heure d'été (New York 21 h UTC en hiver, 20 h en été) ; une horloge unique donne les mêmes verdicts que la version par dates.
- M3 vu par l'outil horodaté et manqué par la version par dates ; pas de fausse alerte quand New York lit Tokyo du jour ou Tokyo lit New York de la veille.
- Simulateur (New York mène Tokyo le lendemain, pas le jour même) ; règle de décision ; verrou.
- **Le nouvel outil a trouvé une fuite dans ma première version du code d'E33** (seuils calculés sur toute la période) avant tout lancement : voir le protocole E33.

## Risques et biais connus
- **Corpus construit par moi** : il montre que cette fuite existe et ce que voit chaque outil, pas sa fréquence dans le code publié (même réserve qu'E08).
- **Heures de clôture fixes** (heures actuelles) : les horaires historiques (Xetra jusqu'à 20 h en 1999–2003, Tokyo 15 h 30 depuis novembre 2024) ne sont pas reconstitués.
- **Clôtures simultanées supposées connues** l'une de l'autre (aucune latence de diffusion).
- L'outil horodaté perturbe toutes les colonnes de la même façon générique ; une colonne de prix est traitée comme une colonne de rendements.

## Résultat
*Lancé le 21/12/2026 après validation (`python -m experiences.e24_fuseaux_outil`, 3 min) ; sorties `resultats/experiences/e24_corpus.csv` et `e24_e08_une_horloge.csv`.*

- **H61 démontrée** : l'outil par dates voit **0** fuite M3 sur 60, l'outil horodaté **60 sur 60**. Les deux donnent **0 fausse alerte** sur les 60 cas propres qu'ils examinent chacun (soit 120 vérifications). 450 dates testées par cas, 0 essai en erreur. Prédiction juste.
- L'outil horodaté trouve chaque fuite M3 par la **troncature** horodatée seule ; les perturbations n'ajoutent rien ici.
- **Secondaire** : sur le corpus simulé d'E08 (un seul marché, 9 cas × 20 graines), les deux outils rendent le **même verdict dans 100 % des cas**, et tous les verdicts sont corrects.
- **Avant le lancement**, l'outil horodaté a trouvé une fuite réelle dans ma première version d'E33 (seuils calculés sur toute la période).
- **Essais** : 0 ; tests : +1 (H61).

## Écarts au protocole
- Aucun.
