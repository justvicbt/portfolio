"""Figure de la validation de la version 2, à partir des CSV versionnés (rien n'est recalculé)."""
import pandas as pd

from paddock.socle.couleurs import AXIS, INK, INK_2, MUTED, SERIES, SURFACE
from paddock.socle.style import noter, plt, titrer, virgules

from .calibration import RESULTATS
from .validation import COUVERTURE, VERDICT

NOMS = {"moteur": ("Moteur", "o"), "repere2": ("Repère 2 : gain des autres", "s"),
        "repere1": ("Repère 1 : rythme constant", "^")}


def _point(ax, y, valeur, bas, haut, couleur, marque, texte):
    ax.plot([bas, haut], [y, y], color=couleur, lw=2, solid_capstyle="round")
    ax.plot(valeur, y, marque, ms=9, color=couleur, mec=SURFACE, mew=2)
    ax.annotate(texte, (haut, y), xytext=(7, 0), textcoords="offset points", va="center", fontsize=9, color=INK)


def figure_validation(resultats=RESULTATS, sortie=RESULTATS.parent / "validation.png") -> None:
    m, c, v = (pd.read_csv(resultats / f"v2_validation_{nom}.csv") for nom in ("mesures", "situations", "verdict"))
    m, c, v = (t[t["version"] == 2] for t in (m, c, v))
    m = m[(m["unite"] == "secondes") & (m["mesure"] == "erreur absolue médiane")].set_index(["horizon", "prevision"])
    n = m["cas"].unstack()
    c, v = c.set_index("situation").rename(columns={"couverture": "valeur"}), v.set_index("condition").loc["C2"]

    fig, (gauche, droite) = plt.subplots(1, 2, figsize=(10.5, 4.2), gridspec_kw={"wspace": 0.5})
    for i, h in enumerate((3, VERDICT)):
        for k, (nom, (libelle, marque)) in enumerate(NOMS.items()):
            r = m.loc[(h, nom)]
            _point(gauche, i * 4 + k, r["valeur"], r["bas_95"], r["haut_95"], SERIES[k], marque,
                   f"{r['valeur'] + 1e-6:.1f} s".replace(".", ","))     # 10,35 s'arrondit à 10,4
    gauche.set_yticks([1, 5], ["3 tours\naprès", "10 tours\naprès"])
    gauche.set(xlim=(0, 15), ylim=(6.8, -0.8), xlabel="Erreur absolue médiane (s)")
    gauche.set_title("Erreur sur l'heure de passage")
    gauche.legend(handles=[plt.Line2D([], [], marker=q, ls="", ms=8, color=SERIES[k], label=n)
                           for k, (n, q) in enumerate(NOMS.values())],
                  frameon=False, fontsize=8.5, labelcolor=INK_2, loc="upper left", bbox_to_anchor=(-0.02, -0.16))

    lignes = [("Tous les cas (critère C2)", v)] + [(nom, c.loc[cle]) for nom, cle in (
        ("Courses solides", "solide"), ("Courses fragiles", "fragile"), ("Sans neutralisation", "sans neutralisation"),
        ("Safety car ou drapeau rouge", "dont safety car ou drapeau rouge"), ("VSC seule", "dont VSC seule"))]
    droite.axvspan(COUVERTURE[0] * 100, COUVERTURE[1] * 100, color=AXIS, alpha=0.35, lw=0)
    droite.annotate("attendu", (80, -0.72), ha="center", va="center", fontsize=8.5, color=INK_2)
    for y, (nom, r) in enumerate(lignes):
        _point(droite, y, *(100 * r[["valeur", "bas_95", "haut_95"]].astype(float)), INK if y == 0 else MUTED, "o",
               f"{100 * r['valeur']:.0f} %")
    droite.set_yticks(range(len(lignes)), [f"{nom}\n{int(r['cas'])} cas" for nom, r in lignes])
    droite.set(xlim=(25, 108), ylim=(len(lignes) - 0.4, -1), xlabel="Temps réels dans l'intervalle à 80 % (%)")
    droite.set_title("Couverture à 10 tours")
    for ax in (gauche, droite):
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0, labelcolor=INK_2)
    titrer(fig, "La version 2 prévoit mieux que les deux repères, et ses intervalles tiennent de peu",
           "Vrais arrêts sous drapeau vert, 2023 et 2024, chaque pilote étant prédit sans ses tours suivants")
    noter(fig, f"Traits : intervalles à 95 %, bootstrap de courses entières. {n.loc[3, 'moteur']} cas à 3 tours et "
               f"{n.loc[VERDICT, 'moteur']} à 10 tours ({n.loc[3, 'repere2']} et {n.loc[VERDICT, 'repere2']} pour le repère 2).", y=-0.2)
    virgules(fig)
    fig.savefig(sortie, dpi=160, bbox_inches="tight")
    plt.close(fig)
