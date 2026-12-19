# Papier du projet (français et anglais)

Article au format des prépublications arXiv, **mis à jour après chaque expérience** consignée au journal.

| Version | Source | PDF |
|---|---|---|
| Français | [`fr/regimes_fr.tex`](fr/regimes_fr.tex) | [`fr/regimes_fr.pdf`](fr/regimes_fr.pdf) |
| English | [`en/regimes_en.tex`](en/regimes_en.tex) | [`en/regimes_en.pdf`](en/regimes_en.pdf) |

- **Figures** : [`figures.py`](figures.py) les régénère depuis les CSV de `resultats/experiences/` (une version par langue). Aucune nouvelle évaluation : la seule figure qui recalcule des séries (courbes de valeur du S&P 500) retrace des variantes déjà évaluées dans E09 et E13.
- **Construire** : `python -m papier.construire` (figures, puis les deux PDF avec [Tectonic](https://tectonic-typesetting.github.io), `brew install tectonic`).
- **Règle de mise à jour** : après chaque expérience, modifier les deux versions de la même façon (chiffres repris des fichiers de résultats, jamais de mémoire), mettre à jour le registre et le journal des essais en annexe, puis reconstruire.
- **Auteur** : anonyme pour l'instant (choix de Victor du 19/12/2026). Question ouverte D9 : déclaration d'usage d'un assistant IA.
