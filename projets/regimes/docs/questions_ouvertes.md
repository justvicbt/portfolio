# Questions ouvertes et décisions à prendre

À trancher par Victor. Chaque décision prise est notée ici, avec sa date et sa raison.

## Décisions de cadrage (plan v2, section 16)

| # | Question | Options | Recommandation | Décision |
|---|---|---|---|---|
| D1 | Quel plan suivre d'abord ? | A, B, C, D, E, F, G, H ([`plans.md`](plans.md)) | B (tuer vite), puis C, avec F en parallèle. **Mise à jour du 18/12/2026, après E09 (conséquence écrite dans le protocole)** : H9 réfutée sur 5 marchés (Nasdaq-100 et 4 autres). Recommandation : **Plan F**, avec le **ciblage de volatilité** comme référence simple (le plus régulier : drawdown réduit sur les 4 marchés, Sharpe proche du buy & hold) ; ne plus ajouter de régimes au détecteur. En parallèle, valoriser le résultat robuste (biais d'anticipation, H5/H12) : Plan C ou D. | **Décidé le 18/12/2026 : F + D.** Plan F (ciblage de volatilité comme référence simple, vers le paper trading) et Plan D en parallèle (outil anti-anticipation, protocole E08). Raison : H9 réfutée sur 5 marchés, biais d'anticipation répliqué partout. |
| D2 | Marché de départ | Indices actions ou ETF / crypto | Actions pour la recherche (historique long), ETF pour la production | |
| D3 | Broker | IBKR / autre / plateforme crypto agréée CASP | À décider après le Plan B | |
| D4 | Budget mensuel (données, serveur) | 0 € (sources gratuites) / ~20–50 € | 0 € tant que le Plan B n'a pas conclu | |
| D5 | Capital maximal engagé en forward | — | Un montant dont la perte totale ne change rien | |
| D6 | Créneau hebdomadaire fixe | — | 2 créneaux de 3 h valent mieux que des sprints irréguliers | |
| D7 | Le projet devient-il le mémoire de MSc ? | Oui (Plan H) / non | À discuter avec l'école : B + C ou B + E s'y prêtent bien | |

## Questions de méthode

| # | Question | Pourquoi elle compte |
|---|---|---|
| Q1 | Quelle période de test « finale », à ne toucher qu'une fois ? **Décidé le 18/12/2026 : le CAC 40 est réservé au test final** (données téléchargées, structure contrôlée, aucune performance calculée). | E00 a déjà regardé 2008–2024 sur le Nasdaq-100 : cette période n'est plus vierge pour ce marché. Il faut réserver un autre marché ou une autre période pour le test final (plan v2, section 9). |
| Q2 | Faut-il compter E00 dans le DSR ? | C'était une mesure de biais, pas une recherche de stratégie. Par prudence, on le compte (15 essais). |
| Q3 | Quelle taille de bloc pour le bootstrap ? | Les régimes durent plus de 20 jours ; des blocs plus longs donnent des IC plus larges (H11). |
| Q4 | Indice ou ETF pour les backtests ? | L'indice n'est pas investissable ; l'ETF a des frais et un historique plus court. Proposition : recherche sur indices, validation sur ETF. |
| Q5 | Publier les résultats négatifs ? | Oui selon la philosophie du portfolio (« je documente ce qui n'a pas marché ») : à confirmer. |
| Q6 | Accès WRDS (CRSP, TAQ) par l'INSEEC ? | Utile pour les coûts réels (E05) et les données sans biais du survivant. |
| Q7 | Langue des livrables publics du banc d'essai (Plan C) | Français (cohérence avec le portfolio) ou anglais (audience internationale) ? |

## Questions pratiques

| # | Question |
|---|---|
| P1 | Supprimer la branche distante `claude/regimes-veille` (voir [`reprendre_sur_mac.md`](reprendre_sur_mac.md)) ? **Fait le 18/12/2026** (sauvegarde locale `sauvegarde-regimes-veille`). |
| P4 | Valider le protocole E05 (`protocoles/E05_couts_crise.md`) avant son lancement. **Validé et lancé le 19/12/2026.** |
| P5 | Valider le protocole E10 (`protocoles/E10_jm_vol_nouveaux_marches.md`) avant son lancement. **Validé et lancé le 19/12/2026.** |
| P6 | Valider le protocole E11 (forward test, `protocoles/E11_forward_vol_spx.md`), puis autoriser l'exécution quotidienne (tâche planifiée macOS, hors du dossier du projet). **Validé et autorisé le 19/12/2026 ; forward démarré.** |
| P7 | Reformuler le critère F4 du Plan F (« battre la référence en forward ») : presque inatteignable sur des durées raisonnables (R35). |
| P2 | Garder les 4 hôtes ajoutés à l'environnement cloud par défaut (arXiv, OpenAlex, Semantic Scholar, Crossref), ou les retirer dans les réglages de l'environnement ? |
| P3 | Ranger le PDF du plan v2 dans `docs/` (versionné) ? |
