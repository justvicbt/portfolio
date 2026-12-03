"""Couleurs communes aux figures et au tableau de bord (sans matplotlib, pour Streamlit)."""
SURFACE, INK, INK_2, MUTED, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"

# Pirelli : rouge, jaune, blanc. Le jaune et le blanc disparaissent sur fond clair : rouge framboise, ocre et bleu,
# vérifiés pour les daltoniens, avec en plus une forme de marqueur par gomme. Pluie : couleurs Pirelli (vert, violet).
COULEUR_GOMME = {"SOFT": "#C0445A", "MEDIUM": "#B98510", "HARD": "#2A64B0",
                 "INTERMEDIATE": "#008300", "WET": "#6250d6", "UNKNOWN": MUTED}
MARQUEUR_GOMME = {"SOFT": "^", "MEDIUM": "o", "HARD": "s"}

# Séries qui ne sont pas des gommes (modèles, scénarios, pilotes d'un duel).
SERIES = ("#2a78d6", "#eb6834", "#1baf7a")
