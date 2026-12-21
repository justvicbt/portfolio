# Journal des essais

Chaque backtest lancé est noté ici, **y compris ceux qui échouent ou qu'on abandonne**. Le nombre total d'essais sert à corriger le Sharpe du meilleur résultat (Deflated Sharpe Ratio, Bailey et López de Prado 2014). Sans ce journal, le meilleur résultat est surestimé (piège 2 du plan).

Règle : une ligne par configuration distincte évaluée sur des données de test, avec date, commit, nombre de variantes et verdict.

**Budget (décidé par Victor le 20/12/2026, revue critique FAI-20) : 200 essais au total avant les tests finaux**. **Deux compteurs** (NP-37, décidé le 20/12/2026) : « variantes » (configurations évaluées sur le test, comptent dans le budget et le DSR) et « tests » (hypothèses tranchées sur le test) (CAC 40, US 1926–1984). Chaque protocole annonce sa consommation avant le lancement. Les tests finaux eux-mêmes sont comptés à part, dans leur préenregistrement unique.

| Date | Essai | Variantes évaluées | Tests | Données | Verdict | Détail |
|---|---|---|---|---|---|---|
| 16/12/2026 | E00 — mesure du biais d'anticipation | 15 (2 modèles × A, B, C + 4 délais ; B' pour le HMM) + référence | 1 (H5) | Nasdaq-100, test 2008–2024 | Biais confirmé et significatif. Version honnête ≈ buy & hold en Sharpe, drawdown −28 % au lieu de −50 % | [e00_anticipation.md](../resultats/experiences/e00_anticipation.md) |
| 18/12/2026 | E03 — placebo du timing (H8) | 4 (HMM et JM D+1 × placebos A et B ; signaux déjà comptés dans E00) | 1 (H8) | Nasdaq-100, test 2008–2024 | H8 non réfutée selon la règle préenregistrée : 98,5 % (HMM) et 95,8 % (JM) des placebos A battus sur le drawdown. Fragile : repose sur l'automne 2008, JM à 94,2 % à coûts ×3 | [e03_placebo.md](../resultats/experiences/e03_placebo.md) |

| 18/12/2026 | E04 — référence et volatilité seule (H9, H17) | 7 (règle 200 j, règle 200 j + vol, ciblage de vol, JM D+1, HMM D+1, HMM progressif, JM × vol) | 2 (H9, H17) | Nasdaq-100, test 2008–2024 | H9 réfutée : JM ≈ ciblage de volatilité (écart de drawdown +0,2 pt, IC [−8,2 ; +12,7] ; Sharpe −0,05, IC [−0,27 ; +0,15]). H17 non réfutée à 10 pb, réfutée à 30 pb (coûts de la règle) | [e04_reference.md](../resultats/experiences/e04_reference.md) |

| 18/12/2026 | E09 — réplication d'E00, E03, E04 sur 4 marchés | 44 (11 par marché : 7 d'E04, 2 variantes B d'E00, 2 placebos A ; S&P 500, DAX, Nikkei 225, FTSE 100) | 5 (H9, H12, H8, H17, H7) | 4 marchés, test 2008–2026 | H9 réfutée sur 4 marchés sur 4 (faible puissance). H12 (biais) non réfutée 4/4. H8 non concluant. H17 non réfutée. H7 non réfutée | [e09_replication.md](../resultats/experiences/e09_replication.md) |

| 18/12/2026 | E08 — harnais anti-anticipation (H46) | **0** (aucune performance calculée : seuls des signaux sont comparés) | 1 (H46) | Corpus de 15 cas × 20 graines (marché simulé + Nasdaq-100 d'E00), 4 dépôts sur marché simulé | H46 non réfutée : version durcie 0 fuite manquée / 200 et 0 fausse alerte / 100 ; version minimale 64 manquées (dont M1 13/20, M2 20/20) | [e08_harnais.md](../resultats/experiences/e08_harnais.md) |

| 19/12/2026 | E05 — coûts de crise (H10) | 20 (ciblage de vol et JM D+1 × coût conditionnel 1/2/4 et ×3 permanent × 5 marchés ; 10 pb et buy & hold déjà comptés) | 1 (H10) | Nasdaq-100 (test 2008–2024), S&P 500, DAX, Nikkei 225, FTSE 100 (test 2008–2026) | H10 non réfutée 5/5 : ratios de réduction de drawdown du ciblage de vol 0,91 à 0,98 sous coût conditionnel. Secondaires non réfutés ; ×3 permanent plus pénalisant (FTSE 0,54) | [e05_couts_crise.md](../resultats/experiences/e05_couts_crise.md) |

| 19/12/2026 | E10 — JM × vol contre vol seul (H47, R32) | 9 (ciblage de vol, JM D+1, JM × vol × 3 marchés jamais vus ; les 5 marchés déjà vus sont confirmatoires, sans essai nouveau) | 1 (H47) | Hang Seng, S&P/TSX, SMI, test 2008–2026 | H47 réfutée 3/3 (règle de H9, faible puissance) : écart de drawdown +20,6 / +10,0 / +2,1 pt, IC contenant zéro. H9 réfutée 3/3 de plus (8 marchés au total) | [e10_jm_vol.md](../resultats/experiences/e10_jm_vol.md) |

| 19/12/2026 | E12 — placebo du ciblage de volatilité (H48) | 16 (placebo par blocs de 60 j et exposition constante × 8 marchés ; le ciblage lui-même déjà compté) | 1 (H48) | 8 marchés déjà vus (confirmatoire), tests 2008–2024/2026 | H48 non concluant : le ciblage bat 95 % de ses placebos (CDaR 95 %) sur 3 marchés sur 8 seulement (NDX, SPX, TSX) ; 6 sur 8 sur le drawdown maximal ; Hang Seng 5 %. Aucun IC contre l'exposition constante n'exclut zéro | [e12_placebo_vol.md](../resultats/experiences/e12_placebo_vol.md) |

| 19/12/2026 | E13 — rendement total et cash rémunéré (H56) | 8 (ciblage de vol, JM D+1, JM × vol et placebos d'E12 × 2 marchés, réévalués avec dividendes et cash) | 1 (H56) | Nasdaq-100 (cash seul) et S&P 500 (^SP500TR), tests 2008–2024/2026 | H56 non réfutée : 0 changement sur 18 contrôles (IC, verdicts H9/H47, rang H48) | [e13_rendement_total.md](../resultats/experiences/e13_rendement_total.md) |

| 20/12/2026 | E14 — test conjoint multi-marchés (H50, ferme R34) | 1 (un test conjoint sur des variantes déjà comptées : JM × vol et ciblage, 8 marchés) | 1 (H50) | 8 marchés déjà vus, fenêtre commune 2008 → 2024-09-27 | H50 réfutée (absence de preuve) : Δ̄ de CDaR +6,7 pt, IC [−3,3 ; +21,0] ; même verdict avec toutes les tailles de blocs ; Hang Seng +27,2 pt | [e14_conjoint.md](../resultats/experiences/e14_conjoint.md) |

**Compteur de tests d'hypothèses : 15.** **Compteur cumulé d'essais (variantes) sur données de test : 124** (budget 200, reste 76 ; 123 avant E14, 115 avant E13, 99 avant E12, 90 avant E10, 70 avant E05, inchangé par E08 ; 26 avant E09, 19 avant E04, 15 avant E03). E00 est une mesure de biais, pas une recherche de stratégie. On le compte quand même, par prudence.
