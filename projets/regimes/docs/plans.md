# Plans possibles

Plusieurs façons de mener le projet, selon le temps disponible et ce que tu veux en tirer : un résultat de trading, une contribution de recherche, une pièce de portfolio, ou un sujet de mémoire. Ils ne s'excluent pas : la fin du document propose une combinaison et un calendrier.

Hypothèse de temps : 6 à 8 h par semaine en alternance (plan v2, section 14).

## Plan en vigueur au 21/12/2026 : la feuille de route du « dossier complet v2 »

Le dossier complet v2 du 20/12/2026 (revues n°2 à n°4, littérature publiée, pistes de découverte ; YAML dans [`dossier_2026-12-20_v2.yaml`](dossier_2026-12-20_v2.yaml), qui remplace [`dossier_2026-12-19.yaml`](dossier_2026-12-19.yaml)) **remplace la recommandation et le calendrier ci-dessous**, gardés comme historique. Les plans A à H restent le vocabulaire de référence.

**Où en sont les plans** :
- **B (tuer vite)** : fait. E03, E04, E05, E09, puis E10, E12, E13, E14. Le détecteur n'apporte rien de mesurable sur 8 marchés ; le ciblage de volatilité résiste aux coûts et au rendement total, mais son timing ne bat nettement le hasard que sur le pire épisode (E12).
- **D (outil anti-anticipation)** : fait. E08, audit de la chaîne, documentation (`outils/README.md`).
- **F (référence en production)** : en cours. Forward E11 (fidélité, 40 séances, fin vers mi-février 2027). Critère F4 à reformuler (P7, F4 v2).
- **C, E, G** : non commencés ; C et E possibles plus tard (papier P3, méta-recherche NP-22).
- **H (mémoire)** : le papier P2 en est la base possible (D7).

**Fil rouge (revue n°5, 21/12/2026)** : une règle de timing en temps réel protège-t-elle mieux qu'une simple baisse d'exposition ? Chaque nouvelle piste doit servir un de ces maillons ; sinon, elle va en réserve.

| # | Question | Réponse au 23/12/2026 |
|---|---|---|
| 1 | Les gains publiés des détecteurs de régime sont-ils réels ? | En bonne part non (E00, E08, E09) |
| 2 | Un détecteur honnête bat-il le ciblage de volatilité ? | Non démontré (E04, E09, E10, E14) |
| 3 | Le ciblage bat-il une exposition plus basse, à prudence égale ? | Non démontré en moyenne (E12, E36) |
| 4 | Où le timing aide-t-il, où coûte-t-il ? | Il coûte en moyenne dans les baisses datées (E46, E30, E48 : −0,10 ; répliqué sur huit autres indices, E49 : −0,07 ; non démontré), au point d'annuler le gain d'une exposition plus basse. Surtout dans les lentes ? Vu sur 7 indices (E46), **non répliqué sur 49 secteurs** (E30) ; à trancher au test final. Pas plus en état de rebond qu'ailleurs (E47) |
| 5 | Peut-on faire mieux que la règle simple ? | Non démontré (E20, E22) ; à exposition égale, le filtre de tendance n'apporte rien de mesurable (E44) ; puis E43 |
| 6 | Est-ce vrai sur des données jamais vues ? | Test final unique, en estimation (D12) |

**Budget restant proposé** (49 essais) : E43 1, NP-25 7, E31 et E32 14 ; marge de 27 avant le test final (libérés : 7 essais de l'étape 2 d'E47, 1 de l'étape B d'E30).

**Quatre papiers** (un papier = une affirmation résumable en une phrase) :

| Papier | En une phrase | Contenu | Données | Échéance indicative |
|---|---|---|---|---|
| **P1** (existant, `papier/`) | Une bonne part des gains publiés des détecteurs vient de décodages qui lisent le test ; en ligne, le détecteur ne bat pas un ciblage de volatilité, dont le timing ne bat lui-même le hasard que sur le pire épisode | E00–E14, DEC-06, NP-21 | déjà vues | janvier 2027 |
| **P2** | Pendant les baisses, le ciblage de volatilité bouge au mauvais moment : H86, **répliquée, pas démontrée** (E49 : −0,069, IC [−0,108 ; −0,029] ; 63 épisodes sur 69 partagent les crises d'E46, et seule la réserve 1885–1984 n'en partage aucune). *Remplace la « loi par épisode » (23/12/2026, P37)* | [plan en une page](p2_plan.md) : E40, E46, E30, E47, E48, E49 | 1990–2026, puis la réserve | après les tests finaux (2027) |
| **P3** (optionnel) | Timing ou prudence ? Placebos à exposition égale sur une centaine de facteurs | DEC-02 | 1985–2026 | printemps 2027 |
| **N1** (note courte) | Surveiller à tout instant un modèle de risque de portefeuille (e-processus) | NP-20, DEC-07, NP-23 | 8 marchés, journal d'E11 | mars 2027 |

**Feuille de route v2** (une ligne = une ou plusieurs sessions ; les tâches ajoutées par la revue n°4 ont un suffixe) :

| # | Phase | Tâche | Papier | État au 21/12/2026 |
|---|---|---|---|---|
| 1 | 1 | Dépendance entre marchés (FAI-14) ; E14 | P1 | **Fait** : n_eff ≈ 1,4 ; H50 non démontrée (effet < 21 pt) |
| 2 | 1 | 12 fiches d'antériorité ; budget d'essais (FAI-20) | Tous | **Fait** : 12 fiches (Kaminski-Lo relu en intégral le 20/12) ; budget 200, deux compteurs |
| 2a | 1 | Correctif circulaire du bootstrap et son test (FAI-24) ; protocole E35 (recalcul des IC, 0 essai) | P1 | **Fait** : 10 statuts secondaires changés sur 336, aucun verdict |
| 2b | 1 | Protocole E36 (placebo conjoint, H72, 1 essai) ; modèle de protocole (règle 1,5, estimand, unité d'inférence, trois statuts) | P1 | **Fait** : H72 non démontrée (p = 0,074) ; modèle mis à jour |
| 2c | 1 | Puissance du test final à partir des dates d'épisodes publiées (NP-35), 0 essai | P2 | **Fait** ([rapport](../resultats/puissance_finale.md)) : 16 à 19 baisses en 1926–1984 ; MDE Spearman 0,56, H49 MDE 9,3 pt contre effet plausible 0,8–2 pt ; phrase de P2 à réduire (D12) |
| 3 | 1 | Pré-test d'autocorrélation sur l'entraînement (NP-28) | P2 | **Fait** ([NP-28](../resultats/experiences/np28_autocorrelation.md)) : ρ ≈ 0 à 20–60 j ; non tranché à 120–250 j ; prédictions d'E17, E20, E22 écrites |
| 4 | 1 | Fuite de fuseau horaire (DEC-06, E33) et cas M3 (NP-21, E24) | P1 | **Fait** : H61 démontrée (E24) ; H70 contredite en médiane, mais meneur-suiveur +2,95 et momentum croisé −0,42 (E33) |
| 5 | 1 | Papier P1 v2 : FAI-17, D9, travaux liés, données ; FAI-23, 25, 28, 33 ; résultats d'E35 et E36 ; endorser | P1 | **Fait** sauf l'endorser (P11) et la relecture extérieure : auteur nommé, travaux liés, données et code, usage de l'IA, annexe des commits (21/12/2026) |
| 5a | 2 | R42 : figer la structure de 1885–1925 (Schwert) sans lire de rendement (NP-34) | P2 | **Fait** (21/12/2026) : usage privé sans redistribution ; structure gelée, 12 155 jours |
| 6 | 2 | Datation Pagan-Sossounov (à relire en intégral) et nuls GARCH et GJR (NP-26, NP-41, E21, H57 v3) | P2 | **Fait** (21/12/2026) : H57 v2 non démontrée (0,29, rang 63 % du nul GARCH), H57 v3 sans objet |
| 7 | 2 | DEC-01 : dérivation, simulation, formule figée, épisodes vus (E28) | P2 | **Fait** (21/12/2026) : H65 non démontrée (R² −0,15) ; la formule classe bien mais surestime le niveau ; recalibrage = piste NP-43 |
| 8 | 2 | Scénarios transplantés et fiche de risque citant SR 26-2 (NP-23) | N1 | **Fait** (21/12/2026) : arrêt déclenché dans les 6 scénarios ; fiche de risque complétée ; sensibilité à σ* à valider |
| 9 | 2 | e-processus sur simulé, puis en ombre sur E11 ; F4 v2 (NP-20) | N1 | **Fait** (21/12/2026) : e-processus figé (M0 = 1,3), contrôlé sur simulé, en ombre sur E11 ; détection lente (≈ 142 séances pour une sous-estimation de 30 %) |
| 10 | 2 | Fin du forward E11 : bilan H45 ; décisions F4, D3, D5 | — | Vers mi-février 2027 |
| 11 | 3 | E22 avec variantes publiées : Wang-Yan et Bongaerts (NP-27) | P2 | **Fait** (21/12/2026) : H58 v2 et H59 v2 non démontrées ; compteur 141 |
| 12 | 3 | Deux vitesses (NP-16, E20), prédiction réécrite avec Kim-Tse-Wald | P2 | **Fait** (21/12/2026) : H55 v2 non démontrée (+5,1 pt) ; compteur 148 |
| 13 | 3 | E30 repensé : 49 secteurs de K. French (NP-56 ; remplace DEC-03) | P2 | **H67 v2 abandonnée sans essai** (22/12/2026, [préparation](e30_preparation.md)) ; **H84 sur les secteurs** : [protocole E30](protocoles/E30_vitesse_secteurs.md) **étape A non passée** (23/12/2026 ; ρ 0,08, seuils 0,15 et 0,25), pas d'étape B ; P2 ne présente plus H84 comme résultat principal |
| 13b | 3 | États en temps réel : le timing coûte-t-il plus en rebond ? (NP-58, H85 v2, E47) | P2 | **Fait** (23/12/2026) : H85 v2 abandonnée, pas d'étape 2 |
| 12a | 3 | Revue n°5 : errata sur 2008, modèle de protocole v3, D13 à D16 (session A) | Tous | **Fait** (22/12/2026) |
| 12b | 3 | Timing et vitesse de la baisse (NP-57, E46) | P2 | **Fait** (22/12/2026) : H84 à porter au test final (0,53 ; p ajusté 0,022 sous GJR) |
| 12c | 3 | Variantes à exposition égale (NP-52, E44) ; intervalle du test final sur simulé (NP-54, E45) | P2 | **E44 fait** (22/12/2026) : H82 non démontrée ; compteur 150 ; **E45 fait** (22/12/2026, [protocole](protocoles/E45_intervalle_final.md)) : sept intervalles retenus |
| 13c | 3 | Effet moyen du timing pendant les baisses (NP-61, H86, E48) : candidat au résultat principal de P2 | P2 | **Fait** (23/12/2026) : H86 portée au test final, en estimation : US 1885–1984 en principal, CAC 40 en secondaire (D17) ; intervalles calibrés ([E45b](protocoles/E45b_intervalle_h86.md)) |
| 13d | 3 | Réplication de H86 sur huit indices jamais utilisés (NP-62, E49) | P2 | **Fait** (23/12/2026, 1 essai) : « répliquée, pas démontrée » ; H86 reste le candidat au résultat principal de P2 |
| 13e | 4 | Simulateur du test final corrigé, H84 et H86 recalibrées, étude D19 (E45c) ; plan de P2 ; brouillon OSF | P2 | **Fait** (23/12/2026), à relire : [E45c](protocoles/E45c_simulateur_final.md), [plan](p2_plan.md), [brouillon OSF](osf_brouillon.md). D19 adoptée, P38 réglé |
| 13f | 4 | Code du test final (E15), verrouillé, répété sur de fausses réserves | P2 | **Validé par la revue n°5 et gelé** au commit `63b5017` (24/12/2026) : [E15](protocoles/E15_test_final.md). Résultat principal enregistré en premier, reprise après panne, format des fichiers contrôlé. Aucune réserve lue, rien n'est déposé |
| 12d | 3 | Comparaison conjointe et horizon de détectabilité (NP-51, E43) ; e-détecteur (NP-55, E34) | P2, N1 | E43 : [protocole](protocoles/E43_comparaison_conjointe.md) en brouillon (24/12/2026), **après le test final** (code gelé) ; E34 à faire |
| 13a | 3 | Cas M4 (fuite d'échelle de Moreira-Muir) dans le corpus de l'outil (NP-40, E38) | P1 | **Fait** (21/12/2026) : M4 vue 20/20 ; H75 non démontrée (gravité dispersée) |
| 14 | 3 | DEC-02 sur 1985–2026 (E29), comparateur multifactoriel (NP-42, H66 v2) | P3 | À faire |
| 15 | 3 | DEC-07 (E34) ; DEC-04, DEC-05 et NP-39 selon le budget | N1, P2 | À faire |
| 16 | 4 | Préenregistrement final unique et public (NP-30, NP-36, NP-33) | P2, P3 | [Brouillon OSF](osf_brouillon.md) écrit pour H86 et H84 (23/12/2026), rien n'est déposé |
| 17 | 4 | Tests finaux, une seule fois : CAC 40, US 1926–1984, US 1885–1925 (R42) ; rédaction de P2 | P2 | À faire |

**Règles propres à cette feuille de route** : préférer les paramètres publiés aux seuils maison (FAI-21) ; une réserve (CAC 40, US 1926–1984) ne se consomme qu'une fois, dans un préenregistrement final unique et public ; aucune donnée d'avant 1985 en exploration ; seul un test sur données jamais vues peut s'appeler découverte ; **budget : 200 essais au total avant les tests finaux** (125 consommés), deux compteurs (variantes, tests) ; un test confirmatoire seulement si MDE ≤ 1,5 × effet plausible ; tout recalcul sur données de test passe par un protocole ; le papier se met à jour après chaque expérience.

## Résumé comparatif

| Plan | En une phrase | Durée | Risque d'échec | Valeur portfolio | Valeur trading | Valeur mémoire |
|---|---|---|---|---|---|---|
| A. Recherche d'abord (plan v2) | Suivre le plan v2 tel quel : actions journalières, MVP à 2 régimes, puis extension | 9–12 mois | Moyen | ★★ | ★★★ | ★★ |
| B. Tuer vite | Faire d'abord les tests qui peuvent invalider le projet (placebo, volatilité seule, coûts de crise) | 1–2 mois | Faible (on apprend dans tous les cas) | ★★ | ★★ | ★★ |
| C. Banc d'essai ouvert | Construire un benchmark public de détecteurs de régime | 3–4 mois | Faible | ★★★ | ★ | ★★★ |
| D. Outil anti-anticipation | Un petit paquet Python qui détecte l'anticipation par troncature, appliqué à de vrais dépôts | 1–2 mois | Moyen (concurrence 2026) | ★★★ | ★ | ★★ |
| E. Méta-recherche | Mesurer combien de papiers de régimes trichent sans le savoir | 2–3 mois | Moyen | ★★★ | — | ★★★ |
| F. Référence en production d'abord | Mettre en production la référence simple, puis ajouter les régimes seulement s'ils battent le live | 3 mois, puis continu | Faible | ★★ | ★★★ | ★ |
| G. Crypto d'abord | Même démarche sur BTC/ETH spot (API gratuites, 24/7) | 6–9 mois | Élevé (peu d'historique) | ★★ | ★★ | ★ |
| H. Mémoire de MSc | Transformer B + C ou B + E en mémoire, avec une partie gouvernance du risque de modèle | Calendrier de l'école | Faible | ★★★ | ★ | ★★★ |

---

## Plan A — Recherche d'abord (plan v2)

Le plan d'origine, enrichi par la veille.

| Phase | Durée | Livrable | Porte de décision |
|---|---|---|---|
| 0. Cadrage | 2 sem. | Marché, broker, budget, critères d'arrêt écrits | — |
| 1. Recherche | 4–5 sem. | 8–10 fiches de lecture (liste dans [`lectures.md`](lectures.md)), choix de 2 détecteurs et 3 stratégies | Chaque stratégie a une raison économique |
| 2. Données + socle | 4 sem. | Pipeline de données, tests anti-anticipation, référence buy & hold et ciblage de volatilité | Données vérifiées |
| 3. MVP | 5–6 sem. | 2 régimes, 2 stratégies, 1 marché, backtest walk-forward | H1, H2 |
| 4. Extension | 6–8 sem. | 3–4 régimes, allocation progressive, matrice stratégie × régime | H3, H4 |
| 5. Validation finale | 3 sem. | Test final unique, DSR, PBO, stress | Critères section 9 du plan |
| 6. Forward A+B | 4–5 mois | Paper trading puis micro-capital | Critères section 10 du plan |
| 7. Production | continu | Montée par paliers | Seuils de drawdown |

**Pour** : complet, mène à un système réel. **Contre** : long, et le risque de découvrir en phase 4 que H3 échoue après 4 mois de travail.
**Amélioration proposée** : insérer le Plan B entre les phases 2 et 3.

## Plan B — Tuer vite (recommandé en premier)

Le but est de savoir en quelques semaines si l'idée de régimes a une chance, avant d'investir dans le MVP.

| Étape | Expérience | Question | Si ça échoue |
|---|---|---|---|
| B1 | E03 — placebo (P28) | Le timing du détecteur vaut-il mieux que des régimes aléatoires de même durée ? | Le détecteur ne sert qu'à réduire l'exposition moyenne → passer au Plan F |
| B2 | E04 — référence et volatilité seule (P31, H9, H17) | Le détecteur bat-il un ciblage de volatilité et une règle simple ? | Le détecteur est un prévisionniste de volatilité déguisé → Plan F |
| B3 | E05 — coûts de crise (P13, H10) | L'avantage survit-il à des coûts réalistes en crise ? | Revoir la fréquence et les ordres, ou Plan F |
| B4 | E00 répliqué sur 4–5 marchés (H12) | Le biais et le gain sur le drawdown sont-ils généraux ? | Se limiter aux marchés où ça tient, ou s'arrêter |

**Durée** : 4 à 8 semaines. Tout réutilise le code d'E00.
**Pour** : rapide, et chaque résultat est publiable (y compris un « non »). **Contre** : ne produit pas de système.

## Plan C — Banc d'essai ouvert de détecteurs (P23)

Construire `regime-bench` : un protocole figé et des données figées pour comparer les détecteurs de régime **en conditions réelles** (inférence en ligne, coûts, délai).

| Étape | Contenu |
|---|---|
| C1 | Jeux de données : 6–10 indices et actifs (actions, obligations, or, BTC), plus des séries simulées à régimes connus (E06) |
| C2 | Interface commune : `fit(X_train)`, `predict_online(X)` → probabilités. Adaptateurs pour la règle simple, HMM (hmmlearn), Markov switching (statsmodels), jump model, sparse JM, BOCPD, K-means, Wasserstein K-means |
| C3 | Métriques : délai de détection et fausses bascules (sur simulé), valeur économique nette (0/1 et progressive), stabilité au réentraînement, temps de calcul |
| C4 | Contrôles : test de troncature automatique sur chaque détecteur (P3), placebo (P28) |
| C5 | Classement publié + rapport + README en anglais |

**Pour** : contribution originale (rien de tel trouvé dans la veille), très visible, réutilisable par le système de trading. **Contre** : pas de rendement direct ; demande de la rigueur d'ingénierie.

## Plan D — Outil anti-anticipation (P3)

Un paquet Python minimal (`lookahead-check`, nom à choisir) : on lui donne une fonction `donnees → signaux`, il tronque à des dates aléatoires et signale toute différence.

| Étape | Contenu |
|---|---|
| D1 | Lire les 3 papiers de 2026 (voir [`lectures.md`](lectures.md)) et se positionner par rapport à eux |
| D2 | Prototype + tests : doit signaler E00-A et E00-B, et laisser passer E00-C |
| D3 | Brancher 5 dépôts de l'audit (dont akash-kumar5 et LSEG), mesurer ce qu'il trouve |
| D4 | Documentation, exemples, publication sous licence permissive |

**Pour** : petit, utile, démontre la compétence « validation de modèle ». **Contre** : des travaux concurrents existent depuis 2026 ; la valeur tient à la simplicité et aux cas réels.

## Plan E — Méta-recherche sur la littérature des régimes (P24, P26)

| Étape | Contenu |
|---|---|
| E1 | Sélectionner dans le corpus les 50 papiers qui backtestent une stratégie à régimes (filtre sur les résumés, puis lecture) |
| E2 | Grille de codage : type de probabilités (filtrées / lissées / non précisé), ajustement (échantillon complet / glissant), coûts, délai, test hors échantillon, nombre de variantes |
| E3 | Codage double : toi + une relecture indépendante (un agent IA qui n'a pas fait le premier codage), puis mesure de l'accord |
| E4 | Répliquer 3–5 papiers avec et sans anticipation (méthode E00) |
| E5 | Note de recherche (8–12 pages) |

**Pour** : très bon sujet de mémoire, résultat publiable même s'il est négatif. **Contre** : lecture lourde ; certains papiers ne donnent pas assez de détails.

## Plan F — Référence en production d'abord

| Étape | Contenu |
|---|---|
| F1 | Panier toujours actif (tendance + ciblage de volatilité) sur 1–3 ETF, backtest honnête |
| F2 | Paper trading 6–8 semaines, puis micro-capital |
| F3 | Pendant ce temps, recherche sur les régimes (Plan B ou C) **sans toucher à la production** |
| F4 | Un détecteur n'entre en production que s'il bat la référence **en forward**, pas seulement en backtest |

**Pour** : le pipeline d'exécution est éprouvé tôt (c'est là que se cachent les bugs coûteux). La référence est déjà un bon résultat selon le plan. **Contre** : moins excitant au début.

## Plan G — Crypto d'abord

Même démarche que A ou B sur BTC et ETH spot, sans levier. Données gratuites (Binance, CCXT), API accessibles, marché 24/7.
**Pour** : facilité d'accès ; les régimes y sont plus marqués. **Contre** : environ 10 ans d'historique, peu de cycles, risque de plateforme, fiscalité spécifique. Le plan v2 conseille d'en faire la phase 2.

## Plan H — Mémoire de MSc

Combiner **B + C** (ou **B + E**) avec un chapitre gouvernance : « Valider un système de trading à régimes comme un modèle bancaire ». Le chapitre gouvernance couvre la fiche de risque de modèle (P30), le registre des hypothèses, le journal des essais et le DSR.
**Pour** : aligne le projet, l'école et le profil conformité + IA + data. **Contre** : dépend du calendrier et des attentes de l'école (à vérifier avec le directeur de mémoire).

---

## Matrice de décision

| Si ta priorité est… | Commence par | Puis |
|---|---|---|
| Savoir vite si l'idée tient | B | F ou A |
| Un projet portfolio marquant | B → C | D |
| Un système qui trade réellement | F (en parallèle de B) | A phases 3–7 |
| Ton mémoire | B → E ou C | H |
| Apprendre au maximum | B → C → A | — |

## Recommandation d'origine (historique, remplacée par la feuille de route ci-dessus) : B puis C, avec F en parallèle dès que possible

1. **Semaines 1–6, Plan B** : E03, E04, E05, puis E00 sur plusieurs marchés. Chaque résultat va dans le journal et le registre.
2. **Semaines 4–10, préparation de F** : pipeline de données propre et référence simple en paper trading (ça tourne seul pendant qu'on cherche).
3. **Semaines 7–20, Plan C** : banc d'essai. Il intègre naturellement P1, P2, P3, P25 et P28.
4. **Ensuite**, selon les résultats de B :
   - le détecteur a de la valeur → Plan A phases 3–7, avec les meilleurs détecteurs du banc ;
   - il n'en a pas → publier les résultats négatifs (B + C), garder la référence en production, et passer à E ou à D.

## Les 10 premières sessions prévues (historique : faites ou remplacées par la feuille de route)

| # | Session (2–3 h) | Entrée | Sortie |
|---|---|---|---|
| 1 | Reprise : environnement, tests, relance d'E00 | [`reprendre_sur_mac.md`](reprendre_sur_mac.md) | E00 identique, tests verts |
| 2 | Lire 2 papiers 2026 sur la fuite temporelle + Shu et al. 2024 | [`lectures.md`](lectures.md) | 3 fiches de lecture |
| 3 | E03 placebo | [`protocoles/E03_placebo.md`](protocoles/E03_placebo.md) | Résultat + journal |
| 4 | E04 référence et volatilité seule | [`protocoles/E04_reference.md`](protocoles/E04_reference.md) | Résultat + journal |
| 5 | Données multi-marchés | [`donnees.md`](donnees.md) | 4–5 marchés téléchargés et vérifiés |
| 6 | E00 multi-marchés + E05 coûts de crise | protocoles | Résultats + journal |
| 7 | Bilan du Plan B : décision écrite | registre | Décision : A, C, E ou F |
| 8 | E06 simulateur | [`protocoles/E06_simulateur.md`](protocoles/E06_simulateur.md) | Générateur testé |
| 9 | E01 lissage à retard fixe + E02 alignement | protocoles | Résultats + journal |
| 10 | Fiche de risque de modèle (P30) + mise à jour du README | — | Documentation |
