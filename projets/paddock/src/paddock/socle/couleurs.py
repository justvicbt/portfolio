"""Couleurs communes aux figures et au tableau de bord (sans matplotlib, pour Streamlit)."""
SURFACE, INK, INK_2, MUTED, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"

# Pirelli : rouge, jaune, blanc. Le jaune et le blanc disparaissent sur fond clair : rouge framboise, ocre et bleu,
# vérifiés pour les daltoniens, avec en plus une forme de marqueur par gomme. Pluie : couleurs Pirelli (vert, violet).
COULEUR_GOMME = {"SOFT": "#C0445A", "MEDIUM": "#B98510", "HARD": "#2A64B0",
                 "INTERMEDIATE": "#008300", "WET": "#6250d6", "UNKNOWN": MUTED}
MARQUEUR_GOMME = {"SOFT": "^", "MEDIUM": "o", "HARD": "s"}

# Séries qui ne sont pas des gommes (modèles, scénarios, pilotes d'un duel).
SERIES = ("#2a78d6", "#eb6834", "#1baf7a")

# Distance RVB sous laquelle deux couleurs se confondent (2026 : Ferrari et Audi 15, Red Bull et Williams 53).
PROCHE = 70


def _rvb(c: str) -> tuple[int, ...]:
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _distance(a: str, b: str) -> float:
    return sum((x - y) ** 2 for x, y in zip(_rvb(a), _rvb(b))) ** 0.5


def couleurs_pilotes(pilotes: list[str], couleurs: dict) -> dict[str, tuple[str, str]]:
    """(couleur, trait) par pilote, dans l'ordre donné : la couleur de son écurie (OpenF1), sinon une de SERIES.

    Un pilote dont la couleur se confond avec celle d'un pilote déjà servi (coéquipier, écuries voisines)
    reçoit une teinte plus foncée et un trait pointillé : la couleur seule ne suffit plus à les distinguer.
    """
    out, prises, defauts = {}, [], iter(SERIES * 3)
    for p in pilotes:
        brute = couleurs.get(p)
        c = f"#{brute.lstrip('#')}" if isinstance(brute, str) and len(brute.lstrip("#")) == 6 else next(defauts)
        trait = "solid"
        if any(_distance(c, q) < PROCHE for q in prises):
            c = "#" + "".join(f"{round(v * 0.6):02x}" for v in _rvb(c))
            trait = "dot"
        prises.append(c)
        out[p] = (c, trait)
    return out
