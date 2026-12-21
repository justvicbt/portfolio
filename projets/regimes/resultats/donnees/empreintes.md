# Empreintes des données utilisées

*Généré le 21/12/2026 à partir des fichiers locaux. Les données elles-mêmes ne sont pas redistribuées (conditions d'utilisation de Yahoo Finance) ; elles restent dans `data/`, non versionné.*

Pour reproduire : `python -m experiences.marches` télécharge les clôtures, puis on compare l'empreinte SHA-256 de chaque fichier `data/marches/<code>.csv` à celle-ci. Yahoo Finance peut réviser ses historiques : un nouveau téléchargement peut donc différer, et les chiffres du papier valent pour ces fichiers-là.

| Code | Marché | Symbole | Téléchargé le | SHA-256 du fichier CSV | Remarque |
|---|---|---|---|---|---|
| SPX | S&P 500 | `^GSPC` | 19/12/2026 | `9cd0757b6dc7a711b8142dc3e67b0de2315cc23ad9b4700451ecf97299fe453a` | indice de prix |
| DAX | DAX | `^GDAXI` | 19/12/2026 | `02f0fbbcab52b2e660fdb6c81326b80c2ededd1a60075638deef363c0a5bbe6b` | indice de RENDEMENT TOTAL (dividendes réinvestis), à la différence des autres |
| N225 | Nikkei 225 | `^N225` | 19/12/2026 | `c8ca2befef6cae8e01baa8e00bb302f0dc8c0bac67b25266ceb46bf485d69fbd` | indice de prix |
| FTSE | FTSE 100 | `^FTSE` | 19/12/2026 | `6fe9d0c709c6fb136f8ac2776a04ebffe41230cba0c76b259c9e212c03690d27` | indice de prix |
| CAC | CAC 40 | `^FCHI` | 19/12/2026 | `1160f19e2e16f5f46208fbe1c6137d6e1b654947b544c10e5cbba1f52b2dce06` | indice de prix — RÉSERVÉ au test final |
| NDX | Nasdaq-100 | `^NDX` | 19/12/2026 | `6086d41a50e7a49b782b034775d771abbb83dadd36b2fa3467039d5874823ad5` | contrôle : comparé au NDX.csv d'E00 |
| HSI | Hang Seng | `^HSI` | 19/12/2026 | `dd3907cf31cc597b4aa8c9ad24f46e3f097cb2a089c4b9d84f96f6599ad9d522` | indice de prix (ajouté pour E10, jamais regardé avant) |
| TSX | S&P/TSX composite | `^GSPTSE` | 19/12/2026 | `b240c17c57fd2c6e5b895b7f239c65fc95916623b27182a678c241c12e524bac` | indice de prix (ajouté pour E10, jamais regardé avant) |
| SMI | SMI | `^SSMI` | 19/12/2026 | `7d0787254ab4d2958c6bcbffd6867e962798eafc3414670a6028d7f2a4f76a38` | indice de prix (ajouté pour E10, jamais regardé avant) |

**Nasdaq-100 d'E00 à E04** : fichier d'origine de la bibliothèque `jumpmodels`, <https://raw.githubusercontent.com/Yizhan-Oliver-Shu/jump-models/master/examples/nasdaq/data/NDX.csv>, SHA-256 du texte téléchargé : `efe225b4e885038b01d642f61ea744c5650efd852e2f77093d09b8898a95922f`.

**Réserve US 1926–1984** : facteurs quotidiens de Kenneth French, gelés par empreinte sans lecture d'un rendement ; voir [`reserve_us.md`](reserve_us.md).
