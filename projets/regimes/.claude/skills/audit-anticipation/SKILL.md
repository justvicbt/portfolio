---
name: audit-anticipation
description: Vérifie qu'un calcul de signaux, de variables ou de régimes n'utilise pas de données futures (anticipation, look-ahead, fuite temporelle), par relecture ciblée puis test de troncature. À utiliser après l'écriture ou la modification de code de signal, de variables, de détecteur ou de backtest, ou pour auditer un dépôt GitHub externe.
argument-hint: "<fichier, fonction ou dépôt à auditer>"
---

# Audit d'anticipation

Les expressions régulières ne suffisent pas : dans l'audit du projet, elles ont raté les deux vraies failles et tous leurs soupçons forts étaient faux (`resultats/veille/audit_verifie.md`). Il faut lire le code **et** l'exécuter.

## 1. Relecture ciblée (liste des pièges connus)
- Régimes décodés d'un bloc : `.predict(X)` d'un jump model ou d'un HMM sur toute la série, `predict_proba` de hmmlearn (lissage avant-arrière), `smoothed_marginal_probabilities` de statsmodels. Exception : le dernier point d'une fenêtre qui s'agrandit, où lissé = filtré.
- Modèle ajusté sur une période qui contient la date de décision.
- Normalisation, PCA, clustering ou seuils (médiane, quantiles) calculés sur tout l'échantillon.
- `shift(-k)` dans une variable (légitime seulement pour une cible), `bfill`, interpolation centrée, `rolling(center=True)`.
- Position appliquée au rendement du même jour (il faut décaler d'un jour).
- Numéros d'états non réalignés après réentraînement (ce n'est pas une anticipation, mais une erreur proche ; voir le protocole E02).
- Étiquettes ex post utilisées comme cibles, sans purge ni embargo.
- Liste de constituants actuelle utilisée pour le passé (biais du survivant).

## 2. Test de troncature (obligatoire pour tout code du projet)
Écris dans `tests/` un test sur le modèle de `tests/test_anticipation.py` :
- recalculer avec les données coupées à plusieurs dates T et comparer avec le calcul complet en T ;
- variante plus forte : remplacer les données après T par du bruit, et le résultat en T ne doit pas changer ;
- ajouter un **test du test** : une version volontairement fautive doit être détectée.

## 3. Rapport
Pour chaque point : fichier:ligne, verdict (faille confirmée / faux positif / à vérifier), preuve (sortie du test ou extrait de code), et effet probable sur les résultats. Ne conclus jamais « faille » sur une simple correspondance de motif.
