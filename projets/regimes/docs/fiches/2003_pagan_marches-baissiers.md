# Fiche de lecture — Pagan & Sossounov (2003), un cadre simple pour les marchés haussiers et baissiers

> **Accès au texte** : **résumé seulement** (article payant) ; contenu tiré du résumé et des notices bibliographiques. Paramètres de l'algorithme non vérifié (texte intégral non lu) : à reprendre de l'article, de l'annexe de Kole et van Dijk (2017) ou du paquet R bbdetection.

- **Référence complète** : Pagan, A. R. & Sossounov, K. A. (2003). *A simple framework for analysing bull and bear markets*. Journal of Applied Econometrics 18(1), 23–46.
- **Lien** : https://doi.org/10.1002/jae.664
- **Lu le** : 20/12/2026 · **Pistes concernées** : NP-26 (datation des épisodes, H57 v2), FAI-21, NP-15

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | Comment dater objectivement les marchés haussiers et baissiers, et quels modèles de rendements les reproduisent ? |
| Données et période | Indices actions, mensuel — non vérifié (texte intégral non lu). |
| Méthode (détecteur, stratégie, allocation) | Algorithme de datation des pics et creux (adapté de Bry-Boschan) avec des durées minimales de phase et de cycle et une censure près des bords — non vérifié (texte intégral non lu). |
| Coûts inclus ? Lesquels ? | Sans objet. |
| Test hors échantillon ? Inférence en ligne ou lissée ? | Sans objet. |
| Délai d'exécution modélisé ? | Sans objet. |
| Nombre de variantes testées (déclaré ou estimé) | non vérifié (texte intégral non lu) |
| Résultat principal (chiffré) | Une simple marche aléatoire explique les marchés haussiers et baissiers aussi bien que des modèles plus riches (résumé). |
| Ce qui est reproductible chez moi | Oui, une fois les paramètres vérifiés ; une version en Python est à écrire et à contrôler contre bbdetection. |
| Doutes, angles morts, signes de surapprentissage | Texte non lu ; règles pensées pour du mensuel, à adapter au quotidien et à documenter. |
| Ce que j'en retiens pour le projet | C'est la définition publiée à utiliser pour dater les épisodes (NP-26) au lieu de seuils maison. Leur résultat impose un modèle nul : une relation trouvée par épisode doit battre ce que produit un marché sans prévisibilité. |

**Verdict** : preuve solide (article très cité), mais à lire en entier avant de coder l'algorithme.
