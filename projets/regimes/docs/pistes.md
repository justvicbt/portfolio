# Pistes de découverte

Le but n'est pas d'assembler l'existant, mais de trouver du nouveau. Chaque piste part d'un **constat** (fait ici ou tiré de la littérature), formule une **hypothèse réfutable** et fixe **à l'avance** le test qui la tue. La plupart échoueront : c'est prévu. Chaque essai, réussi ou non, est noté dans le [journal des essais](journal_essais.md), car le nombre d'essais entre dans le Deflated Sharpe Ratio.

- Registre des hypothèses (une ligne par hypothèse, avec son statut) : [`hypotheses.md`](hypotheses.md)
- Protocoles préenregistrés des premières expériences : [`protocoles/`](protocoles/)
- Antériorité par piste (recherche OpenAlex ciblée) : [`../resultats/veille/anteriorite.md`](../resultats/veille/anteriorite.md)

**Échelle de nouveauté** (provisoire, à confirmer par une recherche ciblée sur Google Scholar et SSRN) :
- 🟢 Rien de proche trouvé : idée potentiellement neuve.
- 🟡 Travaux voisins : la contribution serait une extension, une application ou une mesure.
- 🔴 Déjà fait : utile à répliquer pour apprendre ou pour tester, pas comme découverte.

**Coût** : S = quelques soirées sur le code existant · M = 2 à 4 semaines · L = plus d'un mois ou données nouvelles.

## Pistes actives (feuille de route du dossier complet v2, mise à jour le 21/12/2026)

Cinq au plus en même temps. Les autres attendent, pour ne pas lancer une piste « parce qu'elle est là » (budget de 200 essais avant les tests finaux, 124 consommés ; règle MDE / effet plausible ≤ 1,5).

| Ordre | Piste | Pourquoi maintenant |
|---|---|---|
| 1 | NP-32 / NP-31 — Recalcul des IC (E35) et placebo conjoint (E36) | Tâches 2a et 2b ; protocoles rédigés le 21/12/2026, en attente de validation |
| 5 | Forward E11 | En cours jusqu'à mi-février 2027 |

**Faites** : NP-04 (outils), NP-07 (E12, non concluant), NP-14 (E13, non réfutée), NP-05 (E14, H50 non démontrée, R34 fermée), tâches 1 et 2 du dossier (dépendance, 12 fiches). **Correctif du bootstrap (FAI-24)** fait le 20/12/2026 ; recalcul E35 à valider.

**Gelées** (supposent un détecteur utile, qui n'a montré aucun avantage : H9 réfutée sur 8 marchés) : P1, P2, P4, P10, P11, P12, P27, P32, P33. Elles ne reprennent que dans un banc d'essai de détecteurs (Plan C).

## Vue d'ensemble

| # | Piste | Couche | Nouveauté | Coût | Priorité |
|---|---|---|---|---|---|
| P1 | Lissage à retard fixe · *gelée* | Détecteur | 🟢 | S | ★★★ |
| P2 | Alignement des états au réentraînement · *gelée* | Détecteur | 🟢 (mesure) | S | ★★★ |
| P3 | Harnais anti-anticipation dynamique | Validation | 🟡 (papiers 2026) | M | ★★★ |
| P4 | Incertitude du détecteur → exposition totale · *gelée* | Allocation | 🟢 | S | ★★ |
| P5 | Régimes de stratégies plutôt que de marché | Détecteur | 🟡 | M | ★★ |
| P6 | Détecteur entraîné sur un panel de marchés | Détecteur | 🟡 | L | ★★ |
| P7 | Corrélations et absorption ratio comme variables | Détecteur | 🔴/🟡 | S | ★ |
| P8 | Structure par terme du VIX comme variable | Détecteur | 🟡 | M | ★★ |
| P9 | Détection de ruptures comme déclencheur de réentraînement | Détecteur | 🟡 | M | ★★ |
| P10 | Ensemble de détecteurs, désaccord comme incertitude · *gelée* | Détecteur | 🟢 | S | ★★ |
| P11 | Modèles semi-markoviens (durée explicite) · *gelée* | Détecteur | 🟡 | M | ★ |
| P12 | Régimes multi-échelles (jour × semaine) · *gelée* | Détecteur | 🟡 | M | ★ |
| P13 | Coûts de transaction dépendant du régime | Validation | 🟡 | S | ★★★ |
| P14 | Régimes définis par l'utilité économique | Détecteur | 🟡 | M | ★ |
| P15 | Momentum à vitesse adaptative | Stratégie | 🔴 (Wood et al. 2021) | M | ★ |
| P16 | Ciblage de volatilité conditionnel au régime · *déjà publiée : Bongaerts, Kang & van Dijk 2020, [fiche](fiches/2020_bongaerts_ciblage-conditionnel.md) ; reprise par NP-27* | Stratégie | 🟡 | S | ★★ |
| P17 | Portage crypto (funding) conditionnel au régime | Stratégie | 🟡 | M | ★ |
| P18 | « Crisis alpha » : tendance courte réservée aux crises (contredite, voir NP-16) | Stratégie | 🟡 | S | ★ |
| P19 | Hystérésis optimale sous coûts (zone de non-transaction) | Allocation | 🔴/🟡 | S | ★★ |
| P20 | Rebalancement partiel vers la cible (Gârleanu-Pedersen) | Allocation | 🟡 | S | ★★ |
| P21 | Poids plancher optimal par stratégie | Allocation | 🟢 | S | ★ |
| P22 | Arrêt automatique sur dérive du modèle | Risque | 🟡 | M | ★★ |
| P23 | Banc d'essai ouvert de détecteurs de régime | Validation | 🟢 | L | ★★★ |
| P24 | Combien de papiers de régimes utilisent des probabilités lissées ? | Méta-recherche | 🟢 | M | ★★ |
| P25 | Simulateur à régimes connus (vérité terrain) | Validation | 🟡 | M | ★★★ |
| P26 | Réévaluer les résultats publiés (DSR, PBO) | Méta-recherche | 🟡 | M | ★ |
| P27 | Fréquence de réentraînement optimale · *gelée* | Détecteur | 🟢 | S | ★★ |
| P28 | Test placebo : régimes aléatoires de même durée | Validation | 🟢 (application) | S | ★★★ |
| P29 | Exécution à l'ouverture ou à la clôture | Exécution | 🟡 | S | ★ |
| P30 | Fiche de risque de modèle pour un système à régimes | Gouvernance | 🟢 (format) | S | ★★ |
| P31 | Le détecteur prévoit-il la volatilité plutôt que le rendement ? | Détecteur | 🟡 | S | ★★★ |
| P32 | Régimes asymétriques : entrée rapide, sortie lente · *gelée* | Allocation | 🟢 | S | ★★ |
| P33 | Transfert du détecteur actions vers la crypto · *gelée* | Détecteur | 🟢 | M | ★ |
| P34 | Détecteur sur les rendements intrajournaliers agrégés | Détecteur | 🟡 | L | ★ |
| P35 | Régimes de liquidité crypto (volume, spread, carnet) | Détecteur | 🟡 | L | ★ |
| P36 | LLM comme lecteur de régime (actualités, banques centrales) | Détecteur | 🟡 | L | ★ |

★★★ = à faire en premier (peu coûteux, fort pouvoir de réfutation, ou indispensable au reste).

---

## A. Détecteur de régime

### P1 — Lissage à retard fixe : attendre, mais mieux informé 🟢 S ★★★
**Constat.** Dans E00, 1 à 5 jours de délai supplémentaire ne changent pas le Sharpe de façon mesurable. Le lissage améliore beaucoup l'estimation, mais il est interdit pour la date même. Il devient **légal avec k jours de retard**.
**Hypothèse.** Décider en t avec P(régime en t−k | données jusqu'à t) donne moins de fausses bascules que le filtre retardé de k jours, et un meilleur Sharpe net que le filtre sans retard.
**Test qui tue.** Protocole E00, k = 1 à 5. On abandonne si l'écart de Sharpe apparié (lissage à retard k − filtre) a un IC à 95 % qui contient zéro pour tout k, **et** que les fausses bascules ne baissent pas d'au moins 25 %. Il faut confirmer sur deux autres marchés avant d'y croire.
**Variante.** Mélanger filtre et lissage à retard : position = a·filtre(t) + (1−a)·lissage(t−k|t).
**Antériorité.** Rien trouvé dans la littérature financière ; c'est classique en traitement du signal. → [Protocole E01](protocoles/E01_lissage_retard_fixe.md)

### P2 — Alignement des états au réentraînement 🟢 S ★★★
**Constat.** Un HMM réajusté peut renuméroter ses états. Le dépôt LSEG trade le numéro brut, et aucun dépôt audité ne contrôle ce risque.
**Hypothèse.** En walk-forward avec réajustement mensuel, plus de 2 % des réajustements inversent les étiquettes si on ne les aligne pas, et l'alignement change significativement le résultat.
**Test qui tue.** Moins de 2 % d'inversions sur 3 marchés × 2 modèles : le risque reste théorique, on le documente et on passe.
**Livrable.** Un composant `aligner_etats(ancien, nouveau)` (méthode hongroise sur les centres), testé. → [Protocole E02](protocoles/E02_alignement_etats.md)

### P5 — Régimes de stratégies plutôt que de marché 🟡 M ★★
**Constat.** La question utile n'est pas « dans quel régime est le marché », mais « quelle stratégie marche en ce moment ».
**Hypothèse.** Un jump model sur le vecteur des rendements récents des stratégies (tendance, retour à la moyenne, ciblage de volatilité) alloue mieux qu'un détecteur nourri de variables de marché.
**Test qui tue.** Ablation (H3) : détecteur de marché contre détecteur de stratégies contre poids fixes, avec mêmes stratégies, même allocateur et mêmes coûts. On abandonne si le détecteur de stratégies ne bat pas le détecteur de marché sur au moins 2 marchés sur 3.
**Risque.** Le « factor momentum » existe déjà ; la nouveauté tiendrait à la méthode de détection.
**Antériorité.** Wang, Lin & Mikhelson 2020 (HMM et facteurs) ; Wood, Roberts & Zohren 2021.

### P6 — Détecteur entraîné sur un panel de marchés 🟡 L ★★
**Constat.** Un marché n'offre que deux ou trois crises par période de test (piège 4).
**Hypothèse.** Un détecteur entraîné sur un panel d'indices (variables standardisées par marché, paramètres communs) généralise mieux, sur un marché jamais vu, qu'un détecteur spécifique.
**Test qui tue.** Validation « un marché de côté » sur au moins 6 indices. On abandonne si le panel ne gagne pas sur au moins 4 sur 6.
**Prérequis.** Données multi-marchés propres (voir [`donnees.md`](donnees.md)).

### P7 — Corrélations et absorption ratio comme variables 🔴/🟡 S ★
**Constat.** En crise, les corrélations montent (Ang & Bekaert 2002 ; Kritzman et al., absorption ratio).
**Hypothèse.** Ajouter la corrélation moyenne glissante ou l'absorption ratio aux variables du jump model réduit le délai de détection des crises sans augmenter les fausses bascules.
**Test qui tue.** Délai médian de détection des 5 grandes crises inchangé (à 2 jours près) ou fausses bascules en hausse de plus de 20 %.

### P8 — Structure par terme du VIX comme variable 🟡 M ★★
**Constat.** Le ratio VIX/VIX3M (inversion de la courbe) est un indicateur de stress connu des praticiens, peu utilisé dans les détecteurs académiques.
**Hypothèse.** Il apporte une information de régime **en avance** sur les variables de prix.
**Test qui tue.** Le corrélogramme croisé (variable en t, changement de régime ex post en t+h) n'est pas significatif pour h > 0, ou l'ajout ne réduit pas le délai de détection.
**Limite.** Le VIX3M n'est disponible que depuis 2006–2007 environ (à vérifier), ce qui fait peu de crises.

### P9 — Détection de ruptures comme déclencheur de réentraînement 🟡 M ★★
**Constat.** Les détecteurs de ruptures (BOCPD, PELT) disent « ça change », pas « vers quoi ». On les compare souvent aux HMM comme concurrents.
**Hypothèse.** Utilisés comme **déclencheurs de réentraînement** du jump model (et non comme signal), ils font mieux qu'un réentraînement à date fixe.
**Test qui tue.** Pas d'écart significatif avec le réentraînement mensuel, à nombre de réentraînements égal.

### P10 — Ensemble de détecteurs, désaccord comme incertitude 🟢 S ★★
**Hypothèse.** Le désaccord entre plusieurs détecteurs (règle simple, HMM, jump model, rupture) mesure mieux l'incertitude réelle que l'entropie d'un seul modèle. Réduire l'exposition quand ils divergent améliore le drawdown.
**Test qui tue.** Même grille que P4. On abandonne si le gain n'apparaît pas à l'échelle de 2 marchés.

### P11 — Modèles semi-markoviens (durée explicite) 🟡 M ★
**Constat.** Dans un HMM, la durée d'un régime suit une loi géométrique, ce qui est irréaliste. Lunde & Timmermann 2004 montrent une dépendance à la durée dans les marchés haussiers et baissiers.
**Hypothèse.** Un HSMM, ou une durée minimale imposée, réduit les fausses bascules mieux qu'une pénalité de saut constante.
**Test qui tue.** À délai de détection égal, pas moins de fausses bascules que le jump model.

### P12 — Régimes multi-échelles 🟡 M ★
**Hypothèse.** Un régime hebdomadaire lent, qui fixe l'exposition maximale, combiné à un régime journalier rapide qui module à l'intérieur, fait mieux que chacun seul.
**Test qui tue.** Pas de gain sur le drawdown ni sur le Sharpe par rapport au meilleur des deux pris seul.

### P14 — Régimes définis par l'utilité économique 🟡 M ★
**Idée.** Définir les régimes a posteriori par « quelle stratégie a gagné sur les N jours suivants » (étiquettes ex post, permises pour l'entraînement), puis apprendre un classifieur **causal** à les prévoir. C'est proche du meta-labeling de López de Prado.
**Piège.** Les étiquettes utilisent le futur. Il faut une purge stricte (validation croisée purgée avec embargo).
**Test qui tue.** Le classifieur ne bat pas la persistance naïve (« demain = aujourd'hui »).

### P27 — Fréquence de réentraînement optimale 🟢 S ★★
**Hypothèse.** La performance nette n'est pas monotone en fréquence de réentraînement (jour, semaine, mois, trimestre, jamais) : trop souvent rend le modèle instable, trop rarement le laisse dériver.
**Test qui tue.** Courbe plate : les IC des écarts contiennent tous zéro. C'est alors une bonne nouvelle pour la simplicité.

### P31 — Le détecteur prévoit-il la volatilité plutôt que le rendement ? 🟡 S ★★★
**Constat.** Dans E00, l'essentiel du gain honnête vient de la baisse du drawdown. Le détecteur est peut-être un simple prévisionniste de volatilité déguisé.
**Hypothèse (à réfuter).** Un ciblage de volatilité seul (Moreira & Muir) obtient le même résultat que le détecteur.
**Test qui tue (pour le détecteur).** Si le ciblage de volatilité égale le détecteur (écart de Sharpe et de drawdown non significatif), le détecteur n'apporte rien au-delà de la volatilité. C'est un test central de H3, et il doit passer **avant** tout le reste.

### P33 — Transfert du détecteur actions vers la crypto 🟢 M ★
**Hypothèse.** Un détecteur entraîné sur 30 ans d'actions, avec des variables normalisées (z-scores glissants), fonctionne sur BTC sans réentraînement, mieux qu'un détecteur entraîné sur 10 ans de BTC seul.
**Test qui tue.** Il fait moins bien que le détecteur spécifique sur la période 2018–2024.

### P34 — Détecteur sur variables intrajournalières 🟡 L ★
**Hypothèse.** La volatilité réalisée intrajournalière (Parkinson, Garman-Klass, ou mieux, minutes) réduit le délai de détection.
**Prérequis.** Données intrajournalières (coûteuses pour les actions, gratuites pour la crypto via Binance).

### P35 — Régimes de liquidité crypto 🟡 L ★
**Hypothèse.** En crypto, les variables de liquidité (volume, spread, profondeur du carnet, open interest, funding) détectent les régimes de crise avant les prix.

### P36 — LLM comme lecteur de régime 🟡 L ★
**Idée.** Un LLM lit les communiqués des banques centrales et les gros titres, et produit un score de stress quotidien utilisé comme variable.
**Piège majeur.** Le LLM a été entraîné sur des données qui incluent le futur des dates testées (anticipation par connaissance du modèle). Voir Zhang & Stadie 2026 sur la fuite temporelle des LLM. Seule une évaluation après la date de coupure du modèle a du sens.

**Prérequis ajoutés le 19/12/2026 (NP-12)** : seulement des modèles chronologiquement cohérents (entraînés sur des textes antérieurs à chaque date, He et al. 2025, 2502.21206) ou des textes anonymisés, plus un test de propension d'anticipation (2512.23847, 2612.05165). Non lus : fiches à faire avant tout protocole.

## B. Stratégies


### P15 — Momentum à vitesse adaptative 🔴 M ★
**Antériorité.** Wood, Roberts & Zohren 2021, « Slow Momentum with Fast Reversion » (détection de ruptures + apprentissage profond) ; le dépôt kieranjwood/slow-momentum-fast-reversion est dans l'audit.
**Intérêt.** Répliquer leur résultat avec notre protocole honnête (coûts, inférence en ligne, DSR) pour voir ce qui survit.

### P16 — Ciblage de volatilité conditionnel au régime 🟡 S ★★
**Constat.** Cederburg et al. 2020 montrent que les portefeuilles gérés par la volatilité ne battent pas systématiquement hors échantillon.
**Hypothèse.** Le ciblage de volatilité ne paie qu'en régime de crise. L'activer seulement là améliore le Sharpe et baisse le turnover.
**Test qui tue.** Pas de différence avec le ciblage permanent.

### P17 — Portage crypto conditionnel au régime 🟡 M ★
**Hypothèse.** Le portage cash-and-carry (spot acheté, perpétuel vendu) a un rendement positif hors crise, mais subit des pertes de liquidation en crise. Le couper quand le détecteur signale une crise améliore le ratio rendement/drawdown.
**Antériorité.** He, Manela, Ross & von Wachter 2022, « Fundamentals of Perpetual Futures ».

### P18 — « Crisis alpha » : tendance courte réservée aux crises 🟡 S ★ (rétrogradée le 19/12/2026)
**Contredite par notre propre corpus.** Kurth, Eisler, Rej et Bouchaud 2026 (arXiv 2607.01550) : la tendance rapide (EWM 5–20) a cessé de payer vers 2009 sur les indices actions et les devises (Sharpe 0,84 sur 1995–2009, 0,12 sur 2009–2025), la tendance lente résiste mieux. Remplacée par NP-11 (tendance lente). Erreur de méthode : la piste a été écrite sans fiche d'antériorité.
**Hypothèse.** Un suivi de tendance **court** (5 à 20 jours), activé seulement en régime de crise, capte les baisses prolongées sans payer les allers-retours le reste du temps.
**Test qui tue.** Le drawdown du portefeuille global ne baisse pas, ou le coût en Sharpe hors crise dépasse le gain.

## C. Allocation et risque

### P4 — L'incertitude du détecteur règle l'exposition 🟢 S ★★
**Hypothèse.** Exposition = f(probabilité) × (1 − λ·entropie normalisée). Cette règle réduit le drawdown à Sharpe égal par rapport à la pondération simple par probabilité.
**Test qui tue.** λ choisi sur la validation seulement. Sur le test, on abandonne si le drawdown ne baisse pas d'au moins 10 % relatifs sans perte significative de Sharpe.

### P19 — Hystérésis optimale sous coûts 🔴/🟡 S ★★
**Constat.** La théorie de la zone de non-transaction existe (rebalancement optimal sous coûts). Le plan propose des seuils 0,65/0,45 arbitraires.
**Hypothèse.** Calibrer la largeur de la zone sur le coût réel et la persistance estimée du régime bat les seuils arbitraires.

### P20 — Rebalancement partiel vers la cible 🟡 S ★★
**Antériorité.** Gârleanu & Pedersen 2013 : ne pas aller directement vers la cible, mais y tendre à une vitesse qui dépend des coûts.
**Hypothèse.** Appliquée aux poids des stratégies, cette règle réduit le turnover de plus de 30 % sans perte de Sharpe.

### P21 — Poids plancher optimal 🟢 S ★
**Hypothèse.** Il existe un plancher (0 %, 5 %, 10 %, 20 %) qui maximise la performance après erreur de classification. La courbe a un optimum intérieur.

### P22 — Arrêt automatique sur dérive du modèle 🟡 M ★★
**Idée.** Surveiller la distribution des variables d'entrée (indice de stabilité de population, test de Kolmogorov-Smirnov) et la vraisemblance du modèle. Au-delà d'un seuil, passer automatiquement en mode « référence simple ».
**Antériorité.** Falck, Rej & Thesmar 2022, « When do systematic strategies decay? ».
**Lien avec ton profil.** C'est de la surveillance de modèle au sens réglementaire (SR 11-7, TRIM).

### P32 — Régimes asymétriques : entrée rapide, sortie lente 🟢 S ★★
**Constat.** Les crises arrivent vite et se terminent lentement, par des rebonds violents.
**Hypothèse.** Des seuils asymétriques (sortie du risque rapide, retour lent), ou des pénalités de saut différentes selon le sens de la transition, battent les seuils symétriques.
**Test qui tue.** Sur les 5 grandes crises, pas de réduction du drawdown sans perte de rendement des rebonds.

## D. Validation et méta-recherche

### P3 — Harnais anti-anticipation dynamique 🟡 M ★★★
**Constat.** Les expressions régulières ratent les vraies failles. Il faut exécuter le code.
**Idée.** `verifier_troncature(calcul_signaux, donnees, dates)` : recalculer les signaux avec les données coupées en T et comparer avec le calcul complet.
**Antériorité importante (2026).** Lire d'abord :
- Zhang, Li, Peng & Chen, *When Alpha Disappears: A One-Switch Benchmark for Decision-Time Leakage in Financial Backtests* (arXiv 2605.23959) ;
- Fonseca, *Look-Ahead-Freedom as Temporal Non-Interference* (arXiv 2607.04958) ;
- Bhand & Joshi, *The Illusion of Alpha* (2026).

La contribution possible n'est pas l'idée, mais un **outil Python simple, testé et appliqué à de vrais dépôts**. → [Protocole E08](protocoles/E08_harnais_troncature.md)

### P13 — Coûts de transaction dépendant du régime 🟡 S ★★★
**Constat.** Tous les backtests (le nôtre compris) utilisent un coût constant. Or les spreads explosent en crise, précisément quand le détecteur fait trader.
**Hypothèse.** Avec des coûts qui doublent ou quadruplent en régime de crise (calibrés sur les spreads observés en 2008 et 2020), une partie du gain des détecteurs disparaît.
**Test.** Refaire E00 avec des coûts conditionnels. C'est un test de robustesse obligatoire avant tout forward test.

### P23 — Banc d'essai ouvert de détecteurs de régime 🟢 L ★★★
**Constat.** Aucun dépôt ni papier trouvé ne compare les détecteurs sur un protocole commun (délai, fausses bascules, valeur économique nette, inférence en ligne).
**Idée.** Un banc d'essai public : jeux de données figés, protocole figé, métriques figées, et un classement (règle simple, HMM, jump model, sparse JM, BOCPD, K-means, Wasserstein K-means…).
**Valeur.** C'est la contribution la plus visible pour un portfolio, et elle sert de socle à tout le reste. → [Plan C dans `plans.md`](plans.md)

### P24 — Combien de papiers de régimes utilisent des probabilités lissées pour trader ? 🟢 M ★★
**Idée.** Méta-recherche : dans les papiers du corpus qui backtestent une stratégie à régimes, combien utilisent des probabilités lissées ou un ajustement sur tout l'échantillon ? Lecture des sections méthode d'un échantillon de 30 à 50 papiers.
**Valeur.** Si la proportion est élevée, c'est un résultat publiable (note de recherche), dans la lignée de Harvey, Liu & Zhu 2016.

### P25 — Simulateur à régimes connus 🟡 M ★★★
**Constat.** Sur données réelles, on ne connaît jamais les vrais régimes : on ne peut mesurer ni le délai ni l'erreur de classification.
**Idée.** Simuler des séries avec des régimes **connus** (HMM, semi-markovien, ruptures, volatilité GARCH par régime), calibrées sur les marchés réels. On y mesure ensuite chaque détecteur : délai, fausses bascules, précision.
**Valeur.** C'est la base de P1, P2, P11, P23 et P28. → [Protocole E06](protocoles/E06_simulateur.md)

### P26 — Réévaluer les résultats publiés 🟡 M ★
**Idée.** Prendre 5 papiers ou dépôts de régimes avec des résultats chiffrés, les répliquer avec le protocole honnête, puis calculer le DSR avec un nombre d'essais estimé.

### P28 — Test placebo : régimes aléatoires de même durée 🟢 S ★★★
**Constat.** Un détecteur qui coupe l'exposition 20 % du temps réduit mécaniquement la volatilité. Est-ce qu'il choisit les **bons** moments ?
**Idée.** Générer 1 000 séquences de régimes aléatoires avec la **même distribution de durées** et la **même part de temps investi** que le détecteur, et comparer. On répond ainsi précisément à « le timing a-t-il de la valeur ? ».
**Antériorité.** Sullivan, Timmermann & White 1999 (bootstrap et data snooping) pour l'esprit ; l'application aux durées de régime n'a pas été trouvée. → [Protocole E03](protocoles/E03_placebo.md)

## E. Exécution et gouvernance

### P29 — Exécution à l'ouverture ou à la clôture 🟡 S ★
**Hypothèse.** Décider à la clôture et exécuter à l'ouverture suivante coûte plus que de décider à 15 h 45 et d'exécuter à la clôture (ordres MOC). Pour un signal lent, l'écart est négligeable.

### P30 — Fiche de risque de modèle 🟢 S ★★
**Idée.** Adapter le format des « model cards » et de la documentation de validation bancaire (SR 11-7) à un système de trading à régimes : objectif, données, hypothèses, limites, tests, critères d'arrêt. C'est un livrable fort pour ton profil conformité + IA.

---

## Ordre proposé

1. **Socle de mesure** : P28 (placebo), P31 (le détecteur bat-il la volatilité seule ?), P13 (coûts en crise), P25 (simulateur). Ce sont des tests qui peuvent **tuer** le projet tôt, et il vaut mieux le savoir maintenant.
2. **Améliorations bon marché** : P1, P2, P4, P10, P27, P32.
3. **Contributions visibles** : P3 (après lecture des papiers 2026), P23 (banc d'essai), P24 (méta-recherche), P30.
4. **Stratégies et allocation** (MVP du plan) : P16, P18, P19, P20, P21, puis P5.
5. **Extensions de données** : P6, P8, P33, P34, P35, puis P36 en dernier.

---

## Réservoir d'idées non développées

Idées brutes, sans tri ni vérification. À promouvoir en piste (avec hypothèse et test qui tue) quand l'une devient intéressante.

**Détection**
- R1. Régimes définis sur les **résidus** d'un modèle de facteurs plutôt que sur les rendements bruts.
- R2. Détecteur sur la **dispersion** des rendements entre secteurs (forte dispersion = marché de sélection, faible = marché macro).
- R3. Variables de **breadth** : part des actions au-dessus de leur moyenne 200 jours, nouveaux plus hauts contre nouveaux plus bas.
- R4. Courbe des taux (pente 10 ans − 2 ans) comme variable lente de régime macro.
- R5. Spreads de crédit high yield comme indicateur avancé de stress actions.
- R6. Corrélation actions-obligations (son signe a changé en 2022) comme régime en soi.
- R7. Saisonnalité des régimes : les transitions sont-elles plus fréquentes à certains mois ou autour des réunions de la Fed ?
- R8. Régimes détectés sur la **volatilité implicite** des options crypto (DVOL) plutôt que sur les prix.
- R9. Jump model à pénalité **variable dans le temps** (pénalité plus faible quand la volatilité monte).
- R10. Régime « inconnu » explicite : un troisième état qui absorbe ce qui ne ressemble à rien de connu, avec exposition minimale.
- R11. Comparer le détecteur aux dates officielles de récession du NBER et aux marchés baissiers à −20 % (validation externe de H1).

**Stratégies et allocation**
- R12. Matrice stratégie × régime calculée sur **simulé** (E06) avant le réel, pour savoir ce qu'on peut espérer voir.
- R13. Momentum **cross-sectionnel** de secteurs (ETF sectoriels) conditionné au régime.
- R14. Rotation actions / obligations / or / cash selon le régime, à 4 actifs seulement.
- R15. Couverture par options (achat de puts) seulement en régime de stress : coût contre drawdown.
- R16. Levier modéré (1,2–1,5) en régime calme, 0,5 en stress : la règle survit-elle aux coûts de financement ?
- R17. Allocation par **parité de risque** entre stratégies, plutôt que par probabilités de régime.
- R18. Kelly fractionnaire appliqué à l'exposition, avec un Sharpe estimé par régime (et sa grande incertitude).

**Validation et méthode**
- R19. Rejouer E00 avec **plusieurs graines** et plusieurs initialisations, pour mesurer la variance due au modèle lui-même.
- R20. Validation croisée combinatoire purgée (CPCV) sur la pénalité de saut, contre la pénalité par défaut.
- R21. Mesurer combien de backtests de régimes publiés **commencent juste après** une crise (choix de la date de début).
- R22. « Backtest de l'oracle » : performance avec les vrais régimes ex post, c'est-à-dire le plafond atteignable. L'écart entre l'oracle et l'honnête mesure ce que coûte l'incertitude.
- R23. Courbe « performance en fonction du délai », de 0 à 60 jours : à partir de quel retard le détecteur ne vaut plus rien ?
- R24. Tester si le détecteur bat un simple **stop-loss** de portefeuille (−10 % → cash pendant N jours).

**Outillage et portfolio**
- R25. Petit tableau de bord Streamlit (comme Paddock) : régime courant, probabilités, historique des bascules, comparaison au placebo.
- R26. Rapport automatique hebdomadaire (Markdown) pendant le paper trading.
- R27. Paquet `regimes-bench` installable (`pip`) si le Plan C aboutit.
- R28. Article de blog ou post LinkedIn : « Le biais qui double le Sharpe des stratégies de régimes » (à partir d'E00).

**Ajouts du 18/12/2026 (lectures de la session 3)**
- R29. Variante « protocole Shu » d'E00 : réajustement glissant (fenêtre de 3 000 jours, tous les 6 mois) et λ choisi chaque mois par validation glissante, avec les IC appariés que le papier ne donne pas. L'écart JM − buy & hold devient-il significatif ? Voir [fiche Shu 2024](fiches/2024_shu_jump-model.md).
- R30. Ajouter le « décodage de régime d'un bloc » (Viterbi, lissage, `predict()`) comme sixième interrupteur au banc de Zhang et al. 2026, qui ne le couvre pas. Cela positionnerait E00 comme une extension mesurée de leur banc (lien avec P3, P24). Voir [fiche Zhang 2026](fiches/2026_zhang_one-switch.md).
- R31. Durcir nos tests de troncature contre les trois façons de rater une fuite décrites par Fonseca 2026 : toutes les dates plutôt qu'un échantillon, perturbations de plusieurs amplitudes et signes, et perturbations ciblées pour faire franchir le seuil du régime 0/1. Mesurer combien de fuites plantées chaque version rate. Voir [fiche Fonseca 2026](fiches/2026_fonseca_non-interference.md).
- R32. JM × ciblage de volatilité contre ciblage de volatilité seul (écart apparié non testé dans E04) : le détecteur ajoute-t-il quelque chose **par-dessus** la volatilité ? À préenregistrer, et seulement sur un autre marché que le Nasdaq-100. Voir [E04](../resultats/experiences/e04_reference.md). **→ H47, protocole [E10](protocoles/E10_jm_vol_nouveaux_marches.md) (19/12/2026)** : JM × vol déjà calculé en estimation ponctuelle sur les 5 marchés d'E04/E09, donc test principal sur 3 marchés jamais vus.
- R33. Règle 200 jours seule : meilleur drawdown et meilleur Calmar d'E04, sans modèle. À traiter comme du bruit tant qu'elle n'est pas confirmée sur les marchés de H12.
- R34. Le JM × vol a un écart de drawdown ponctuel positif contre le ciblage de vol seul sur **8 marchés sur 8** (+1,6 à +20,6 pt, E04, E09, E10), sans aucun IC significatif. Vrai petit effet ou hasard corrélé (2008 et 2020 partout) ? Il faudrait un critère qui a de la puissance, fixé à l'avance (par exemple un test sur les drawdowns de tous les épisodes, pas seulement le maximum). Attention : le timing du JM en 2008 tient en partie au calendrier (déjà hors du marché au début du test, voir [E10](../resultats/experiences/e10_jm_vol.md)). Garde-fou de lecture : des marchés corrélés comptent pour moins de 8. Avec n_eff = n / (1 + (n − 1) ρ), 8 marchés dont les écarts ont une corrélation ρ = 0,5 valent environ 1,8 marché indépendant (formule d'effet de plan, rappelée par un guide de @kocer_eth lu le 19/12/2026). Mesurer ρ sur les séries d'écarts avant toute lecture du « 8 sur 8 ». **20/12/2026** : dépendance mesurée (hebdomadaire 0,66 sur 2008–2026, n_eff ≈ 1,4, `resultats/experiences/dependance_marches.md`) ; test conjoint préenregistré : [E14](protocoles/E14_conjoint.md). **Fermée le 20/12/2026 : H50 réfutée** (Δ̄ +6,7 pt, IC [−3,3 ; +21,0]).
- R35. **Forward test du ciblage de vol (Plan F, F2) : enveloppe et critère d'arrêt écrits le premier jour.** (1) Simuler avant de commencer la distribution des résultats sur la durée prévue (bootstrap par blocs des rendements d'entraînement) : drawdown médian, pire 1 sur 20, part des chemins perdants. (2) Écrire d'avance le niveau qui coupe le forward (sortie de l'enveloppe, pas « quand ça fait mal »). (3) Dire ce que le forward peut mesurer : avec un Sharpe de 0,6, atteindre t = 2 demande environ (2 / 0,6)² ≈ 11 ans ; 6 à 8 semaines ne mesurent donc que la fidélité d'exécution (H44, H45), pas l'avantage. Conséquence pour F4 (« un détecteur n'entre en production que s'il bat la référence en forward ») : critère presque inatteignable, à reformuler. Source des idées : guide de @kocer_eth (sections 16, 18, 20), lu le 19/12/2026.
- R36. **Limites dans du code que la stratégie ne peut pas modifier** avant le micro-capital (Plan F) : position maximale, perte journalière qui arrête, liste fermée d'actifs, nombre d'ordres par jour, clés d'API sans droit de retrait. Chaque ordre refusé est journalisé. Source : même guide (section 14). À relier à D3 (broker).
- R37. Calibrer les coûts de crise (barème ×1/2/4 d'E05) par des estimateurs de spread sur prix quotidiens d'ETF (Roll, Corwin-Schultz, Abdi-Ranaldo), sur 2008, 2020 et 2022 (revue critique FAI-11 ; Aldridge 2026, 2606.29018, non lu).
- R38. Décider d'agir par une règle d'arrêt optimal sur le filtre plutôt que par un seuil fixe (Engelund 2026, 2610.20366, non lu) ; sur simulé (E06) d'abord (NP-08).

## Pistes de la revue critique du 19/12/2026 (NP-01 à NP-14)

Source : document « Régimes : revue critique, veille arXiv étendue et nouvelles pistes » fourni par Victor le 19/12/2026. Numéros d'hypothèses et de protocoles proposés, vérifiés libres. Les papiers cités n'ont pas encore de fiche : en faire avant tout protocole (règle proposée par FAI-05).

| ID | Piste | Hyp. | Protocole | Coût | Priorité |
|---|---|---|---|---|---|
| NP-01 | Ère US jamais vue 1926–1984 comme second test final (figer les données maintenant, lancer en dernier) | H49 | E15 | S / M | ★★★ (figer) |
| NP-02 | Tournoi estimateur × contrôleur pour le ciblage de vol | H51 | E16 | M | ★★ |
| NP-03 | Frein de drawdown par-dessus le ciblage de vol | H52 | E17 | S | ★★ |
| NP-04 | Mesures sur plusieurs épisodes (CDaR, CED, Ulcer, durée sous l'eau, CVaR) et puissance | — | outil | S | ★★★ |
| NP-05 | Test conjoint multi-marchés (ferme R34) | H50 | E14 | S | ★★ |
| NP-06 | Exposition réglée par une borne conforme de la volatilité | H53 | E18 | M | ★ |
| NP-07 | Placebo du ciblage de volatilité (même exigence que pour le détecteur) | H48 | E12 | S | ★★★ |
| NP-08 | Décision par arrêt optimal plutôt que par seuil | — | R38 | L | ★ |
| NP-09 | Multi-actifs simple (actions, obligations, or) sous contrôle de vol | H54 | E19 | M | ★★ |
| NP-10 | Anticipation impossible à écrire (`DonneesADate`) et registre de toutes les exécutions | — | outil | M | ★★★ |
| NP-11 | Tendance lente comme complément de crise (remplace P18) | H55 | E20 | S | ★ |
| NP-12 | Conditions d'un LLM sans anticipation (mise à jour de P36) | — | doc | S | ★ |
| NP-13 | Signatures et Wasserstein seulement dans un banc d'essai (Plan C) | — | Plan C | M | ★ |
| NP-14 | Réanalyse en rendement total et cash rémunéré | H56 | E13 | S | ★★★ |

## Pistes du dossier complet du 19/12/2026 (NP-15 à NP-30, DEC-01 à DEC-07)

Source : `docs/dossier_2026-12-19.yaml` (PDF chez Victor). « Remplacée » = la version publiée ou reformulée fait foi.

| ID | Piste | Hyp. | Protocole | Papier | État |
|---|---|---|---|---|---|
| NP-15 | Taxonomie des épisodes : tester le mécanisme d'E12 | H57 | E21 | P2 | Seuils maison **remplacés par NP-26** |
| NP-16 | Défense à deux vitesses : ciblage + tendance lente | H55 v2 | E20 | P2 | **Fait** (E20, 21/12/2026) : H55 v2 non démontrée ; le ciblage seul reste la référence |
| NP-17 | Ciblage par la seule volatilité baissière | H58 | E22 | P2 | **Remplacée par NP-27** (Wang-Yan) |
| NP-18 | Règle de réentrée maison | H59 | E22 | P2 | **Retirée au profit de NP-27** (Bongaerts), gardée en réserve |
| NP-19 | Diagramme de phase simulé : où chaque défense gagne | H60 | E23 | P2 | À faire |
| NP-20 | Surveillance valide à tout instant (e-valeurs) ; F4 v2 | — | outil | N1 | **Outil fait** le 21/12/2026 ([`np20_surveillance.md`](../resultats/np20_surveillance.md)) : 0 % de fausses alertes (calibré), 3 % à la frontière (borne 5 %), sous-estimation de 30 % détectée en 142 séances (médiane) ; en ombre sur E11 |
| NP-21 | Fuseaux horaires : nouveau type de fuite pour l'outil | H61 | E24 | P1 | **Fait** le 21/12/2026 : H61 démontrée |
| NP-22 | Placebo des stratégies publiées (méta-recherche) | H62 | E25 | — | À faire |
| NP-23 | Scénarios transplantés et fiche de risque (SR 26-2) | — | outil | N1 | **Fait** le 21/12/2026 (E39 et fiche de risque) ; sensibilité à σ* à valider |
| NP-24 | Rendre le papier publiable | — | doc | P1 | **En grande partie** (21/12/2026) : reste l'endorser et la relecture extérieure (P11) |
| NP-25 | Retour de l'idée d'origine : régime défini par la vitesse des pertes | H63 | E26 | P2 | À faire ; tranche D8 |
| NP-26 | Datation publiée (Pagan-Sossounov) et modèle nul | H57 v2 | E21 | P2 | **Fait** (E21, 21/12/2026) : H57 v2 non démontrée, au niveau du nul GARCH |
| NP-27 | E22 avec variantes publiées : Wang-Yan et Bongaerts | H58 v2, H59 v2 | E22 | P2 | **Fait** (E22, 21/12/2026) : ni Wang-Yan ni Bongaerts ne battent le standard de façon démontrée ; Bongaerts tourne 5,7 fois moins |
| NP-28 | Pré-test d'autocorrélation (Kaminski-Lo) | — | exploratoire | P2 | **Fait** le 21/12/2026 ([NP-28](../resultats/experiences/np28_autocorrelation.md)) : aucun momentum ni retour à la moyenne sur l'entraînement |
| NP-29 | Régime de sentiment (Barroso-Detzel) | H64 | E27 | — | ★, à faire si budget |
| NP-30 | Préenregistrement public et horodaté des tests finaux | — | doc | P2, P3 | À faire avant E15 |
| DEC-01 | Loi de la protection du ciblage et de la taxe de reprise | H65 | E28 | P2 | À faire (théorie et simulation d'abord) |
| DEC-02 | Timing ou prudence, sur ~100 facteurs | H66 | E29 | P3 | À faire (1985–2026 seulement) |
| DEC-03 | L'effet de levier prédit-il où le ciblage protège ? | H67 | E30 | P2 | À faire |
| DEC-04 | Empreinte endogène / exogène d'un choc pour réinvestir | H68 | E31 | P2 | ★★, selon budget |
| DEC-05 | La foule des fonds à volatilité cible | H69 | E32 | P2 | ★★, selon budget |
| DEC-06 | Le prix d'une erreur de fuseau horaire | H70 | E33 | P1 | **Fait** le 21/12/2026 : H70 contredite en médiane ; grave pour S2 et S3 |
| DEC-07 | Détecter plus tôt la panne d'un modèle de risque | H71 | E34 | N1 | À faire |

**Réserve ajoutée** :
- R39. Exécuter à l'ouverture européenne avec l'information de la dernière clôture américaine (liée à NP-21).
- R40. Protection convexe (options, VIX) contre les sauts de nuit (arXiv 2607.00883), en attente de données gratuites.
- R41. Les jours où le ciblage sort sont-ils ceux où tout le marché sort ? Recouvrement avec les jours de volume et de volatilité extrêmes, puis multiplicateur de coût spécifique dans E05 (BCE 2020, FMI 2018).

## Pistes de la revue n°4 (dossier v2, 20/12/2026 : NP-31 à NP-42)

| ID | Piste | Hyp. | Protocole | Papier | État |
|---|---|---|---|---|---|
| NP-31 | Placebo conjoint d'E12 (corrige le décompte du résumé, FAI-23) | H72 | E36 | P1 | **Fait** le 21/12/2026 : H72 non démontrée (+6,4 pt, p = 0,074) |
| NP-32 | Recalcul des IC : blocs circulaires, centre bootstrap, IC basique, n_eff de la statistique | — | E35 | P1 | **Fait** le 21/12/2026 : 10 statuts secondaires changés sur 336, aucun verdict ; n_eff de la statistique ≈ 2,9 |
| NP-33 | Prédire le CAC 40 avant de le lire (intervalle de prédiction préenregistré) | H73 | test final | P2 | À faire (phase 4) ; **H73 retirée du test final** (23/12/2026), non testée |
| NP-34 | Agrandir la réserve : quotidien américain 1885–1925 (Schwert), figé sans lecture | H49 étendue | R42 | P2 | **Fait** le 21/12/2026 : structure de 1885–1925 gelée sans lecture (12 155 jours, fermeture de 1914 visible), [`reserve_schwert.md`](../resultats/donnees/reserve_schwert.md) |
| NP-35 | Puissance du test final calculée maintenant, à partir des dates d'épisodes publiées | — | outil | P2 | **Fait** le 21/12/2026 ([rapport](../resultats/puissance_finale.md)) |
| NP-36 | Ordre fixe des hypothèses du test final (gatekeeping) | — | doc | P2 | À faire (phase 4) |
| NP-37 | Deux compteurs, nombre effectif de variantes, budget d'erreur en ligne | — | doc + code | — | **Décidé** : deux compteurs, budget de 200 conservé, règle LORD non retenue |
| NP-38 | Trois statuts et bornes d'effet ; TOST dans le modèle de protocole | — | doc | P1 | **Fait** le 21/12/2026 (`_modele.md`, H9, H47, H50) |
| NP-39 | Fuite de connaissance chez les agents : conception anonymisée et décalée | H74 | E37 | — | À faire si crédits |
| NP-40 | Une fuite publiée : la constante d'échelle de Moreira-Muir (cas M4) | H75 | E38 | P1 | **Fait** (E38, 21/12/2026) : M4 vue 20/20 ; gravité dispersée ; outil enrichi de la gravité par métrique |
| NP-41 | H57 v3 : nul GJR contre GARCH symétrique, pour isoler l'effet de levier | H57 v3 | E21 | P2 | **Fait** (E21) : sans objet |
| NP-42 | P3 : comparateur multifactoriel conditionnel et réduction bayésienne | H66 v2 | E29 | P3 | À faire (tâche 14) |

- R42. Réserve US quotidienne 1885–1925 (Schwert 1990) : figer la structure sans lire un rendement (comme `reserve_us.py`), après vérification de la disponibilité et de la licence du fichier ; testée une seule fois avec le CAC 40 et 1926–1984.
| NP-43 | Loi de protection recalibrée en niveau (DEC-01) : la formule figée classe bien les épisodes (rang 0,72) mais surestime la protection de 0,23 (E28). Corriger le niveau (par exemple par un facteur fixé sur simulé ou par un mécanisme manquant, comme la remontée d'exposition avant de nouvelles pertes), sans régler sur les épisodes de 1990–2026, désormais vus | H65 v2 | à définir | P2 | **Fait** le 21/12/2026 : deux mécanismes réfutés ou trop faibles ; **loi v2 = v1 − 0,1121** (décalage mesuré sur l'entraînement), figée, à tester seulement sur la réserve ([`np43_mecanisme.md`](../resultats/np43_mecanisme.md)) |

## Pistes de la revue n°5 (édition développée, 21/12/2026 : NP-44 à NP-60)

Source : PDF chez Victor, annexe dans [`revue_2026-12-21_n5.yaml`](revue_2026-12-21_n5.yaml). Fil rouge : *une règle de timing en temps réel protège-t-elle mieux qu'une simple baisse d'exposition ?* « Maillon » renvoie à ses six questions ([`plans.md`](plans.md)). NP-47 est absorbée par NP-60.

| ID | Piste | Maillon | Hyp. | Protocole | Essais (D14) | État |
|---|---|---|---|---|---|---|
| NP-57 | Le coût du timing suit-il la vitesse de la baisse ? | 4, 6 | H84 | E46 | 0 | **Fait** (22/12/2026) : corrélation 0,53, dépasse les deux nuls ; H84 au test final, en secondaire de H86 (D18) ; **non répliquée sur les secteurs** (E30, 23/12/2026) |
| NP-52 | Deux vitesses et Wang-Yan à exposition égale | 5 | H82 | E44 | 2 | **Fait** (22/12/2026) : H82 non démontrée (+0,1 pt à exposition égale) |
| NP-53 | Reclasser la crise de 2008 | 4 | — | erratum, E46 | 0 | **Errata faits** le 22/12/2026 (E28, E40, NP-43, fiche de risque, papier) ; recalcul fait dans E46, chiffres de la revue confirmés |
| NP-45 | Règle de puissance v2 et facteurs de prudence | tous | — | modèle v3 | 0 | **Fait** le 22/12/2026 ([`facteurs_prudence.md`](facteurs_prudence.md)) |
| NP-54 | Calibrer l'intervalle du test final sur simulé | 6 | — | E45 | 0 | **Fait** (22/12/2026, [E45](protocoles/E45_intervalle_final.md)) : sept intervalles retenus, à citer dans le dépôt OSF |
| NP-51 | La règle simple est-elle difficile à battre, et en combien d'années le saurait-on ? | 5 | H81 | E43 | 1 | [Protocole](protocoles/E43_comparaison_conjointe.md) en brouillon (24/12/2026), sans code ni calcul ; après le test final |
| NP-56 | E30 repensé : 49 secteurs, une seule statistique | 4 | H67 v2, H84 | E30 | 2 → 1 | **H67 v2 abandonnée sans essai** (22/12/2026, [préparation](e30_preparation.md)) ; **H84 sur les secteurs : [protocole E30](protocoles/E30_vitesse_secteurs.md) écrit** (23/12/2026), étape A **non passée** le même jour (ρ 0,08, seuils 0,15 et 0,25) ; pas d'étape B, 0 essai dépensé |
| NP-55 | Un détecteur de panne qui ne s'endort pas | risque | H83 | E34 | 0 | À faire ; ne pas toucher à l'ombre sur E11 |
| NP-60 | Préenregistrement OSF pour données existantes, avec a priori | 6 | H78 | test final | 0 | **[Brouillon](osf_brouillon.md) écrit** (23/12/2026), rien n'est déposé ; absorbe NP-36 et NP-47 ; H78 retirée |
| NP-48 | Garde-fous de la réserve 1885–1925 (t + 2, cash, 1914) | 6 | H49 étendue v2 | R42 | 0 | À faire avant le préenregistrement final ; **fermeture de 1914 réglée** (23/12/2026 : aucune interpolation), H49 étendue v2 retirée |
| NP-44 | Preuve d'antériorité par l'activité GitHub | tous | — | procédure | 0 | À faire par Victor (export de l'activité) ; push avant lancement décidé (D13) |
| NP-58 | États en temps réel : le rebond explique-t-il le coût ? | 4 | H85 v2 | E47 | 0 | **Fait, abandonnée** (23/12/2026, [E47](protocoles/E47_etat_rebond.md)) : un jour de rebond ne coûte pas plus qu'un autre ; l'étape 2 (7 essais) n'a pas lieu |
| NP-61 | Le timing coûte-t-il en moyenne pendant les baisses ? (ajoutée le 23/12/2026, hors revue n°5) | 4, 6 | H86 | E48 | 0 | **Fait** (23/12/2026, [E48](protocoles/E48_timing_moyen.md)) : effet moyen −0,099, −0,082 sans frais, sous les deux nuls ; H86 portée au test final, non démontrée ; sept fiches d'antériorité |
| NP-62 | H86 se retrouve-t-elle sur des indices jamais utilisés ? (ajoutée le 23/12/2026) | 4, 6 | H86 | E49 | 1 | **Fait** (23/12/2026, [E49](protocoles/E49_replication_indices.md)) : H86 répliquée, pas démontrée (−0,069, IC [−0,108 ; −0,029]) ; presque toutes les crises sont communes avec E46 ; univers fixé par une [règle](e49_univers.md) commitée avant le téléchargement |
| NP-59 | Fiche de contrôle des fuites pour backtests de régimes | 1 | — | P1 | 0 | À faire |
| NP-49 | Base mécanique pour la loi de protection | 4 | H79 | E41 | 0 | À faire |
| NP-50 | Scénarios choisis par règle, face à une exposition constante | risque | H80 | E42 | 0 | À faire |
| NP-46 | Journal de calibration des prédictions | tous | H77 | doc | 0 | Probabilités écrites depuis E46 ; rétrospectif à faire |
