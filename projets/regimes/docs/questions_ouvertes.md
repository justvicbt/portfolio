# Questions ouvertes et décisions à prendre

À trancher par Victor. Chaque décision prise est notée ici, avec sa date et sa raison.

## Décisions de cadrage (plan v2, section 16)

| # | Question | Options | Recommandation | Décision |
|---|---|---|---|---|
| D1 | Quel plan suivre d'abord ? | A, B, C, D, E, F, G, H ([`plans.md`](plans.md)) | B (tuer vite), puis C, avec F en parallèle. **Mise à jour du 18/12/2026, après E09 (conséquence écrite dans le protocole)** : H9 réfutée sur 5 marchés (Nasdaq-100 et 4 autres). Recommandation : **Plan F**, avec le **ciblage de volatilité** comme référence simple (le plus régulier : drawdown réduit sur les 4 marchés, Sharpe proche du buy & hold) ; ne plus ajouter de régimes au détecteur. En parallèle, valoriser le résultat robuste (biais d'anticipation, H5/H12) : Plan C ou D. | **Close le 21/12/2026** : remplacée par la feuille de route du dossier v2 ([`plans.md`](plans.md)) |
| D2 | Marché de départ | Indices actions ou ETF / crypto | Actions pour la recherche (historique long), ETF pour la production | **Décidé le 21/12/2026** : indices pour la recherche, ETF (S&P 500) si un jour production |
| D3 | Broker | IBKR / autre / plateforme crypto agréée CASP | À décider après le Plan B | **Reportée (21/12/2026)** : après la fin d'E11 et les trois conditions F4 v2 remplies ; aucun argent réel d'ici là |
| D4 | Budget mensuel (données, serveur) | 0 € (sources gratuites) / ~20–50 € | 0 € tant que le Plan B n'a pas conclu | **Décidé le 21/12/2026** : 0 € (sources gratuites, Mac personnel) tant que rien n'est démontré |
| D5 | Capital maximal engagé en forward | — | Un montant dont la perte totale ne change rien | **Reportée (21/12/2026)** : avec D3, après E11 et F4 v2 |
| D6 | Créneau hebdomadaire fixe | — | 2 créneaux de 3 h valent mieux que des sprints irréguliers | **Décidé le 21/12/2026** : pas de créneau fixe ; sessions à la demande, le forward tourne seul |
| D7 | Le projet devient-il le mémoire de MSc ? | Oui (Plan H) / non | À discuter avec l'école : B + C ou B + E s'y prêtent bien | **À discuter avec l'école (21/12/2026)** ; une page de présentation pour le directeur de mémoire est possible |
| D10 | Agrandir la réserve avec le quotidien américain 1885–1925 (R42) ? | Oui / non / plus tard | Oui : quarante ans de crises jamais vues (FAI-27) | **Acceptée le 20/12/2026 ; licence tranchée le 21/12/2026** : la page de Schwert ne porte qu'un copyright, sans conditions ; usage privé pour la recherche, sans redistribution, Schwert (1990) cité. Structure gelée ([`reserve_schwert.md`](../resultats/donnees/reserve_schwert.md)) |
| D11 | Deux compteurs et règle de seuil en ligne (NP-37) ? | Deux compteurs ; ou tout NP-37 (LORD) ; ou rien | Deux compteurs, garder 200 | **Décidé le 20/12/2026** : deux compteurs (variantes, tests), budget de 200 conservé, LORD non retenu (dépendance entre tests sur les mêmes marchés) |
| D12 | Que dire au test final, vu sa puissance (NP-35, [rapport](../resultats/puissance_finale.md)) ? | (a) H49 en estimation et phrase de P2 réduite (« estimée sur 1985–2026, puis confrontée à 1885–1984 ») ; (b) garder les tests confirmatoires | (a), sauf si E21/E28 trouvent une corrélation de rang ≥ 0,30–0,37 | **Décidé le 21/12/2026** : **H49 préenregistrée comme estimation** (écart de CDaR, IC, borne) ; phrase de P2 réduite : « estimée sur 1985–2026, puis confrontée à 1885–1984 » |
| D13 | Pousser chaque protocole avant son lancement, avec un délai de relecture (FAI-37) ? | Oui / non | Oui, dès la prochaine expérience | **Décidé le 22/12/2026 : oui.** Le protocole est poussé, puis Victor choisit son délai de relecture avant de valider |
| D14 | Compter 1 essai par statistique conjointe sur un univers fixé d'avance (FAI-52) ? | Oui / garder 1 essai par marché | Oui, à partir d'E44, sans recompter le passé | **Décidé le 22/12/2026 : oui, à partir d'E44.** À dire clairement : cette règle est plus souple que celle d'E20 et E22, et elle est adoptée quand le budget se resserre. E36 comptait déjà ainsi. Un essai par actif reste compté si l'on choisit ensuite un actif ou une variante |
| D15 | ~~Mettre H84 en tête du test final ?~~ **Remplacée par D18** | Oui / non / selon E46 | Seulement si E46 la soutient | **Décidé le 22/12/2026 : oui, si E46 conclut « à porter au test final »**, en estimation et avant H49. **Condition remplie le 22/12/2026** (E46). Inchangé par E30 (23/12/2026, étape A non passée), comme écrit d'avance |
| D16 | Reformuler la condition 4 de F4 v2 (e-processus jamais au-dessus de 20 pendant le forward) ? | Oui / non | Oui : surveillance continue, pas une preuve à 40 séances | **Décidé le 22/12/2026 : oui** (texte dans P7) |
| D17 | Place et fenêtre de H86 au test final (P35) ? | US 1885–1984 / trois réserves | Trois réserves (un peu plus puissantes) | **Décidé le 23/12/2026 : US 1885–1984 en principal, CAC 40 en secondaire**, en estimation, après H84 (D15 ; ordre changé par D18). Intervalles calibrés sur simulé ([E45b](protocoles/E45b_intervalle_h86.md)) : percentile ×1 et Student ×1, **recalibrés par [E45c](protocoles/E45c_simulateur_final.md)**. Sur le CAC 40 (4 épisodes environ), l'intervalle n'apprend presque rien |
| D18 | Quel ordre pour H86 et H84 au test final ? (remplace D15) | H84 en tête / H86 en tête | H86 en tête | **Décidé le 23/12/2026, avant toute lecture de la réserve : H86 en tête, H84 en secondaire.** Raisons : H84 n'est pas répliquée sur 49 secteurs (E30) ; sa marge dans E46 est réduite par l'erratum (p ajusté d'environ 0,03 sous GJR, corrélation requise 0,51 pour 0,53 observé) ; H86 est répliquée sur huit indices jamais utilisés (E49). **Secondaires de H86, avec leurs nuls** : écart avec l'exposition moyenne de toute la période, et pertes de 10 à 20, 20 à 35 et plus de 35 % |
| D19 | Test final : période d'ajustement des nuls, et σ* ? | Chaque fenêtre de la réserve, au lancement / paramètres 1990–2007 | Proposition de Victor : nuls ajustés sur chaque fenêtre de la réserve par le même code ; 1990–2007 en secondaire ; σ* du S&P 500 1990–2007 inchangé. **Soutenue par la simulation ([E45c](protocoles/E45c_simulateur_final.md))** : équivalente dans un monde calme ; dans un monde agité, 5,5 % de fausses alertes contre 1,5 %, et 82 % de puissance contre 59 % à −0,075 | **Adoptée telle que proposée (Victor, 23/12/2026)** |
| D9 | Papier (`papier/`) : nom de l'auteur, et déclaration d'usage d'un assistant IA ? | Anonyme / nom de Victor ; avec ou sans déclaration | **Dossier complet (FAI-17)** : nom de Victor + courte déclaration (code et rédaction assistés, protocoles et décisions validés par l'auteur). arXiv demande que l'auteur assume tout le contenu, refuse une IA comme auteur et attend qu'un usage important d'IA soit signalé ; un dépôt anonyme ne s'accorde pas avec ce cadre | **Tranchée le 21/12/2026** : « Victor Bessaguet, chercheur indépendant », déclaration d'usage de l'IA, lien vers le dépôt public dans la section données et code |
| D8 | L'idée d'origine (une stratégie par régime : H2, H3) est-elle abandonnée ou reportée ? | Abandonnée (le dire dans le README, geler H2/H3) / reportée (tester H2 sur simulé E06, puis multi-actifs NP-09) | Revue critique FAI-07 : elle n'a jamais été testée, donc elle n'est pas réfutée ; le README doit le dire **Dossier complet** : réponse proposée « reportée », tranchée par NP-25 (H63) : si un sélecteur par vitesse des pertes ne bat pas le minimum simple, l'idée d'origine est abandonnée avec une raison mesurée. | **Décidé le 21/12/2026** : **reportée** ; H2 et H3 gelées ; NP-25 tranchera en phase 3 si le budget le permet |

## Questions de méthode

| # | Question | Pourquoi elle compte |
|---|---|---|
| Q1 | Quelle période de test « finale », à ne toucher qu'une fois ? **Décidé le 18/12/2026 : le CAC 40 est réservé au test final** (données téléchargées, structure contrôlée, aucune performance calculée). **Ajout du 19/12/2026 (revue critique FAI-08, choix de Victor)** : réserver aussi l'ère US 1926–1984 (Kenneth French, quotidien), jamais touchée, parce que le CAC 40 est très corrélé au DAX et au FTSE déjà vus. | E00 a déjà regardé 2008–2024 sur le Nasdaq-100 : cette période n'est plus vierge pour ce marché. Il faut réserver un autre marché ou une autre période pour le test final (plan v2, section 9). |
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
| P8 | Valider le protocole E12 (`protocoles/E12_placebo_vol.md`, placebo du ciblage de volatilité) avant son lancement. **Validé et lancé le 19/12/2026 : non concluant.** |
| P9 | Valider le protocole E13 (`protocoles/E13_rendement_total.md`, rendement total et cash, États-Unis) avant son lancement. **Validé et lancé le 19/12/2026 : non réfutée.** |
| P10 | Valider le protocole E14 (`protocoles/E14_conjoint.md`, test conjoint JM × vol − vol, 1 essai) avant son lancement. **Validé et lancé le 20/12/2026 : réfutée.** |
| P14 | ~~Valider le protocole E35~~ : validé et lancé le 21/12/2026 (10 statuts secondaires changés, aucun verdict). |
| P15 | ~~Valider le protocole E36~~ : validé et lancé le 21/12/2026 (H72 non démontrée). |
| P16 | ~~Valider E24~~ : validé et lancé le 21/12/2026 (H61 démontrée). |
| P17 | ~~Valider E33~~ : validé et lancé le 21/12/2026 (H70 contredite en médiane). |
| P18 | ~~Valider E21~~ : validé et lancé le 21/12/2026 (H57 v2 non démontrée). |
| P19 | ~~Valider E28~~ : validé et lancé le 21/12/2026 (H65 non démontrée). |
| P20 | ~~Valider E39~~ : validé et lancé le 21/12/2026. **Reste** : relire `docs/fiche_risque_modele.md` ; décider d'une sensibilité des scénarios ramenée à σ* (nouveau calcul sur données de test, 0 essai). **Décidé le 21/12/2026** : sensibilité des scénarios à σ* oui (avenant E39b, lancé le 21/12/2026 : protection modeste, de 42 à 98 % de la perte subie) ; fiche de risque relue par Victor plus tard. |
| P21 | ~~Valider E40~~ : validé et lancé le 21/12/2026 (le timing domine). |
| P22 | ~~Valider E22~~ : validé et lancé le 21/12/2026 (H58 v2 et H59 v2 non démontrées). |
| P23 | ~~Valider E20~~ : validé et lancé le 21/12/2026 (H55 v2 non démontrée). |
| P24 | ~~Valider E38~~ : validé et lancé le 21/12/2026 (H75 non démontrée). |
| P25 | ~~Valider E46~~ : validé et lancé le 22/12/2026 (H84 à porter au test final). |
| P26 | ~~Valider E44~~ : validé et lancé le 22/12/2026 (H82 non démontrée). |
| P27 | Exporter l'activité GitHub du dépôt (`gh api repos/justvicbt/portfolio/activity`) comme preuve de l'ordre protocole puis résultat (NP-44) ? |
| P28 | ~~Valider E45~~ : validé et lancé le 22/12/2026 (sept intervalles retenus, aucun échec au contrôle). |
| P29 | ~~Valider E47, étape 1~~ : validé le 22/12/2026, lancé le 23/12/2026 (H85 v2 abandonnée, pas d'étape 2). |
| P30 | ~~Réexaminer H84 sur les 49 secteurs~~ : **décidé le 23/12/2026**, on la teste en deux étapes (E30). |
| P31 | ~~Valider l'étape A d'E30~~ : validée et lancée le 23/12/2026 (non passée, pas d'étape B). |
| P32 | Quel résultat principal pour P2, maintenant que H84 ne l'est plus (E30) ? **Candidat retenu le 23/12/2026 : H86** (E48, répliquée par E49) ; rien d'acquis tant que les réserves n'ont pas parlé. |
| P33 | ~~Valider le protocole E48~~ : validé et lancé le 23/12/2026 (H86 portée au test final, non démontrée). |
| P34 | Lire Girgin 2026 (SSRN 7564983), l'article le plus proche de H84 et H86, que je n'ai pu lire qu'en résumé (la revue n°5 en a donné trois détails). Puis Lai 2026 (SSRN 7600220), sur le coût du ciblage. |
| P35 | ~~Fenêtre et place de H86 au test final~~ : décidé le 23/12/2026 (D17). |
| P36 | ~~Valider le protocole E49~~ : validé et lancé le 23/12/2026 (« répliquée sur des indices jamais utilisés, pas démontrée »). |
| P37 | ~~Présenter H86 dans le texte de P2 ?~~ : oui, décidé le 23/12/2026. Résultat principal, « répliquée, pas démontrée », avec l'IC par grappes ; phrase et [plan de P2](p2_plan.md). P1 n'est pas modifié. |
| P38 | ~~Avenant sur l'intervalle de H86~~ : accepté et calculé le 23/12/2026. Percentile ×1 retenu sur 4 000 histoires neuves (90,1 % au contrôle) ; le repli Student ×1 n'a pas servi. |
| P39 | Test final : **code validé par la revue n°5 et gelé au commit `63b5017`** (24/12/2026) ; nuls du CAC 40 ajustés sur 1990–2026 confirmés. Victor ne donne pas de prédiction. Lui restent : la relecture du [texte à déposer](osf_deposit_en.md), le dépôt OSF, puis sa validation dans [E15](protocoles/E15_test_final.md). Rien n'est déposé. |
| P11 | Trouver un *endorser* arXiv pour le papier P1 (enseignant de l'INSEEC ou de l'ESSCA actif en q-fin) et une relecture extérieure avant tout dépôt (FAI-17, NP-24). **Plus tard (21/12/2026)**, à la main de Victor ; compléter aussi le prénom de Gençay (2026). |
| P12 | Préenregistrement public et horodaté des tests finaux (OSF ou équivalent, ou au minimum un tag signé poussé) avant de lancer E15 et le CAC 40 (FAI-22, NP-30). **Décidé le 21/12/2026 : OSF** (Victor crée le compte et dépose le fichier préparé). |
| P13 | Fusionner `regimes` dans `main` à chaque jalon pour que le portfolio public soit à jour (FAI-19) ; jamais sans accord. Jalon possible : E12 à E14, fiches et papier. **Fait le 21/12/2026** : fusion `11b9863` poussée sur main, avec l'accord de Victor. |
| P7 | Reformuler le critère F4 du Plan F (« battre la référence en forward ») : presque inatteignable sur des durées raisonnables (R35). **Texte proposé par la revue critique (FAI-10)** : un détecteur entre en production s'il (1) bat la référence dans un backtest préenregistré, avec un DSR ≥ 0,95 calculé sur le compteur complet ; (2) passe un forward de fidélité (H45) ; (3) reste dans l'enveloppe simulée du forward. Le forward devient une porte de sécurité, pas de performance. **F4 v2 (dossier complet, NP-20)** : ajouter (4) un e-processus de calibration jamais au-dessus de 20 pendant le forward. À valider par Victor, à la fin d'E11.  **Décidé le 21/12/2026 : F4 v2 adopté** : backtest préenregistré avec DSR ≥ 0,95, forward fidèle (H45), e-processus de calibration jamais au-dessus de 20 (NP-20, tâche 9). **Limite mesurée (NP-20, 21/12/2026)** : sur 40 séances, l'e-processus ne détecte presque jamais une sous-estimation de 30 % (délai médian 142 séances) ; « jamais au-dessus de 20 » est nécessaire mais pas suffisant sur un forward aussi court. **Condition 4 reformulée (D16, 22/12/2026)** : l'e-processus est une **surveillance continue**, pendant et après le forward ; une alerte (20 ou plus) suspend le modèle. Rester sous 20 pendant les 40 séances d'E11 ne prouve rien : même une forte sous-estimation passerait le plus souvent inaperçue. |
| P2 | Garder les 4 hôtes ajoutés à l'environnement cloud ? **Décidé le 21/12/2026 : gardés** (veille). |
| P3 | Ranger le PDF du plan v2 dans `docs/` ? **Décidé le 21/12/2026 : non** (le YAML dans `docs/` suffit). |
