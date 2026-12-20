---
name: journal-essai
description: Consigne une expérience terminée dans le journal des essais, met à jour le compteur cumulé, le registre des hypothèses et le protocole. À utiliser à la fin de chaque expérience ou backtest évalué sur des données de test, y compris en cas d'échec ou d'abandon.
argument-hint: "<numéro d'expérience EXX>"
---

# Consigner un essai

1. Lis le protocole `docs/protocoles/EXX_*.md` et les sorties dans `resultats/experiences/`.
2. Ajoute une ligne à `docs/journal_essais.md` : date, essai, nombre **exact** de variantes évaluées sur le test, données, verdict, lien. Mets à jour le **compteur cumulé**.
3. Remplis les sections « Résultat » et « Écarts au protocole » du protocole. Ne modifie pas les autres sections : si le protocole n'a pas été suivi, dis-le dans « Écarts ».
4. Mets à jour le statut des hypothèses concernées dans `docs/hypotheses.md` (✅ / ❌ / non concluant), avec un lien vers le résultat.
5. Si le meilleur Sharpe du projet change, recalcule le Deflated Sharpe Ratio avec le compteur cumulé (Bailey & López de Prado 2014) et note-le.
6. Ajoute une entrée datée à `docs/JOURNAL_SESSION.md` : ce qui a été fait, ce qui a surpris, la suite.
7. Mets à jour le **papier** (`papier/fr/regimes_fr.tex` et `papier/en/regimes_en.tex`, de la même façon dans les deux langues, chiffres repris des fichiers de résultats), puis `python -m papier.construire`. Voir `papier/README.md`.
