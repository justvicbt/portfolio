# Journal des essais

Chaque backtest lancé est noté ici, **y compris ceux qui échouent ou qu'on abandonne**. Le nombre total d'essais sert à corriger le Sharpe du meilleur résultat (Deflated Sharpe Ratio, Bailey et López de Prado 2014). Sans ce journal, le meilleur résultat est surestimé (piège 2 du plan).

Règle : une ligne par configuration distincte évaluée sur des données de test, avec date, commit, nombre de variantes et verdict.

| Date | Essai | Variantes évaluées | Données | Verdict | Détail |
|---|---|---|---|---|---|
| 16/12/2026 | E00 — mesure du biais d'anticipation | 15 (2 modèles × A, B, C + 4 délais ; B' pour le HMM) + référence | Nasdaq-100, test 2008–2024 | Biais confirmé et significatif. Version honnête ≈ buy & hold en Sharpe, drawdown −28 % au lieu de −50 % | [e00_anticipation.md](../resultats/experiences/e00_anticipation.md) |
| 18/12/2026 | E03 — placebo du timing (H8) | 4 (HMM et JM D+1 × placebos A et B ; signaux déjà comptés dans E00) | Nasdaq-100, test 2008–2024 | H8 non réfutée selon la règle préenregistrée : 98,5 % (HMM) et 95,8 % (JM) des placebos A battus sur le drawdown. Fragile : repose sur l'automne 2008, JM à 94,2 % à coûts ×3 | [e03_placebo.md](../resultats/experiences/e03_placebo.md) |

**Compteur cumulé d'essais sur données de test : 19** (15 avant E03). E00 est une mesure de biais, pas une recherche de stratégie. On le compte quand même, par prudence.
