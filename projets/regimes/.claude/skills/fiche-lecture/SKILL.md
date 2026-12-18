---
name: fiche-lecture
description: Rédige une fiche de lecture d'une demi-page pour un papier de recherche (finance quantitative, régimes de marché, backtests) au format du projet. À utiliser quand Victor donne un papier (PDF, lien arXiv, DOI ou titre) à résumer, ou dit « fais la fiche de ce papier ».
argument-hint: "<lien arXiv, DOI, chemin PDF ou titre>"
---

# Fiche de lecture

1. Récupère le texte : le PDF fourni, ou la page arXiv (résumé + PDF). Si tu n'as pas accès au texte intégral, dis-le en tête de fiche et limite-toi au résumé, en marquant les champs « non vérifié ».
2. Remplis **toutes** les rubriques de `docs/fiches/_modele.md`. Sois factuel et cite la section ou le tableau du papier pour chaque chiffre.
3. Points d'attention propres au projet, à vérifier explicitement dans le papier :
   - probabilités de régime **filtrées** ou **lissées** ? Modèle ajusté sur tout l'échantillon ou en glissant ?
   - coûts de transaction (combien ?), délai d'exécution, test hors échantillon réel ;
   - nombre de variantes ou paramètres essayés (pour estimer un Deflated Sharpe Ratio) ;
   - période de test : combien de crises contient-elle ?
4. Termine par un **verdict** (idée / preuve faible / preuve solide) et par les pistes du projet concernées (`docs/pistes.md`).
5. Enregistre dans `docs/fiches/AAAA_premier-auteur_mot-cle.md`. Ajoute une ligne « fiche faite » à côté du papier dans `docs/lectures.md`.

Ne recopie pas de longs passages du papier (droits d'auteur) : reformule.
