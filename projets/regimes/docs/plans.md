# Plans possibles

Plusieurs façons de mener le projet, selon le temps disponible et ce que tu veux en tirer : un résultat de trading, une contribution de recherche, une pièce de portfolio, ou un sujet de mémoire. Ils ne s'excluent pas : la fin du document propose une combinaison et un calendrier.

Hypothèse de temps : 6 à 8 h par semaine en alternance (plan v2, section 14).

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

## Recommandation : B puis C, avec F en parallèle dès que possible

1. **Semaines 1–6, Plan B** : E03, E04, E05, puis E00 sur plusieurs marchés. Chaque résultat va dans le journal et le registre.
2. **Semaines 4–10, préparation de F** : pipeline de données propre et référence simple en paper trading (ça tourne seul pendant qu'on cherche).
3. **Semaines 7–20, Plan C** : banc d'essai. Il intègre naturellement P1, P2, P3, P25 et P28.
4. **Ensuite**, selon les résultats de B :
   - le détecteur a de la valeur → Plan A phases 3–7, avec les meilleurs détecteurs du banc ;
   - il n'en a pas → publier les résultats négatifs (B + C), garder la référence en production, et passer à E ou à D.

## Les 10 prochaines sessions (CLI sur le Mac)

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
