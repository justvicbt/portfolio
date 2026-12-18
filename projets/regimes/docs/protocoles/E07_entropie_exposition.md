# E07 — L'incertitude du détecteur règle l'exposition totale

- **Hypothèses** : H37, H21 · **Pistes** : P4, P10 · **Statut** : brouillon

## Question
Réduire l'exposition quand le détecteur hésite améliore-t-il le drawdown sans coûter de Sharpe ?

## Méthode
- p(t) = probabilité haussière filtrée (jump model continu ou HMM).
- Entropie normalisée : H(t) = −[p log p + (1−p) log(1−p)] / log 2, entre 0 et 1.
- Exposition = p(t) × (1 − λ·H(t)), avec λ ∈ {0 ; 0,25 ; 0,5 ; 0,75 ; 1}.
- **Choix de λ** : modèle entraîné sur 1990–2000, λ choisi sur la validation 2001–2007 en maximisant le Calmar. Ensuite, le modèle est réentraîné sur 1990–2007 et un seul λ est évalué sur le test.
- Variante ensemble (P10) : incertitude = écart-type des probabilités de 4 détecteurs (règle, HMM, JM, BOCPD).

## Variantes et nombre d'essais
Sur le test : p seul, p × (1 − λ*·H), p × (1 − λ*·désaccord) = 3 (+3 au journal ; les 5 valeurs de λ en validation sont notées à part).

## Critère de décision
- **H37 non réfutée** si le drawdown baisse d'au moins 10 % relatifs par rapport à p seul, sans baisse significative du Sharpe.

## Résultat
*(à remplir)*
