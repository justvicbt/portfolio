# Fiche de lecture — Kaminski & Lo (2014), quand les règles d'arrêt arrêtent-elles les pertes ?

> **Accès au texte** : **résumé seulement** : le dépôt du MIT a refusé le téléchargement automatique ; contenu tiré du résumé et de la page du dépôt. Tous les champs détaillés sont non vérifié (texte intégral non lu).

- **Référence complète** : Kaminski, K. M. & Lo, A. W. (2014). *When do stop-loss rules stop losses?* Journal of Financial Markets 18, 234–254.
- **Lien** : https://doi.org/10.1016/j.finmar.2013.07.001 (version auteur : dspace.mit.edu, handle 1721.1/114876)
- **Lu le** : 20/12/2026 · **Pistes concernées** : NP-28 (pré-test d'autocorrélation), NP-03 (frein, H52), NP-16

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | Quand une règle d'arrêt des pertes (passer en actif sans risque après une perte) améliore-t-elle le rendement espéré ? |
| Données et période | Données quotidiennes de futures sur indices et mensuelles 1950–2004 (version de travail) — non vérifié (texte intégral non lu). |
| Méthode (détecteur, stratégie, allocation) | Cadre analytique : « prime d'arrêt » et « ratio d'arrêt » selon le processus des rendements — non vérifié (texte intégral non lu). |
| Coûts inclus ? Lesquels ? | non vérifié (texte intégral non lu) |
| Test hors échantillon ? Inférence en ligne ou lissée ? | non vérifié (texte intégral non lu) |
| Délai d'exécution modélisé ? | non vérifié (texte intégral non lu) |
| Nombre de variantes testées (déclaré ou estimé) | non vérifié (texte intégral non lu) |
| Résultat principal (chiffré) | Sous l'hypothèse de marche aléatoire, une règle d'arrêt simple réduit toujours le rendement espéré ; elle ne peut ajouter de la valeur qu'en présence de momentum. Certaines règles ajouteraient 50 à 100 pb par mois pendant les périodes d'arrêt (version de travail) — à vérifier. |
| Ce qui est reproductible chez moi | La condition (momentum à l'horizon de la règle) se teste sur notre entraînement (NP-28). |
| Doutes, angles morts, signes de surapprentissage | Texte non lu ; chiffres empiriques non vérifiés. |
| Ce que j'en retiens pour le projet | Avant tout frein, toute réentrée ou toute tendance : mesurer l'autocorrélation aux horizons concernés sur l'entraînement (NP-28). Sans momentum, prédire que la règle coûte du rendement. |

**Verdict** : idée solide (résultat analytique connu), preuve non vérifiée ici faute de texte intégral. **À relire en entier** avant tout protocole qui en dépend.
