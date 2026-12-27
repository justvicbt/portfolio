"""Vue d'ensemble : classement au tour courant, positions et écart au leader tour par tour."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from paddock.tableau import ui
from paddock.tableau.text import join_and, plural

race, lap = ui.sidebar()
sk = int(race["session_key"])
laps = ui.load("race_laps", sk)
windows = ui.load("neutralisations", sk, laps)
results = ui.load("results", sk)

st.title(f"{ui.CIRCUIT_LABEL.get(race['circuit'], race['circuit'])} {race['year']}")
st.caption("Rejeu à partir des données OpenF1 de la course. Positions et écarts recalculés à partir des heures "
           "de passage sur la ligne.")


def compte(w: pd.DataFrame) -> str:
    n = w["status"].value_counts()
    return ", ".join(f"{n[k]} {nom}" for k, nom in (("SC", "SC"), ("VSC", "VSC"), ("RED", "drapeau rouge")) if k in n) or "aucune"


def resume() -> list[tuple[str, str, str, str | None]]:
    """La course entière, indépendamment du tour courant : vainqueur, écart, neutralisations, stratégie."""
    out = []
    if len(results):
        w = results.iloc[0]
        couleur = ui.couleurs(sk, [w["driver"]])[w["driver"]][0]
        out.append(("Vainqueur", w["driver"], w["team"] or "", couleur))
        if len(results) > 1:
            second = results.iloc[1]["driver"]
            fin = laps[(laps["driver"] == second) & (laps["lap_number"] == laps["lap_number"].max())]
            gap = fin["gap_to_leader_s"].dropna()
            out.append(("Écart du 2e", ui.fmt(gap.iloc[0], 3, "s") if len(gap) else "au moins un tour", second, None))
        st_w = ui.load("stints", sk)
        st_w = st_w[st_w["driver"] == w["driver"]].sort_values("stint_number")
        if len(st_w):
            gommes = " → ".join(ui.COMPOUND_LABEL.get(c, c) for c in st_w["compound"])
            out.append(("Stratégie du vainqueur", gommes, plural(len(st_w) - 1, "arrêt"), None))
    out.append(("Neutralisations", compte(windows), "sur toute la course", None))
    return out


st.subheader("La course en bref")
gauche, droite = st.columns([3, 2], gap="large")
with gauche:
    ui.cartes(resume())
with droite:
    trace = ui.load("circuit_trace", sk)
    if trace.empty:
        st.caption("Pas de tracé du circuit pour cette course : OpenF1 n'a pas les positions de son tour le plus "
                   "rapide, ou la course a été chargée avant l'ajout du tracé (relancer `python -m paddock charger`).")
    else:
        fig = go.Figure(go.Scatter(
            x=trace["x"], y=trace["y"], mode="markers", showlegend=False,
            marker=dict(size=5, color=trace["speed_kmh"], colorscale="Viridis", colorbar=dict(title="km/h", thickness=10)),
            hovertemplate="%{marker.color:.0f} km/h<extra></extra>"))
        fig.add_trace(go.Scatter(x=trace["x"].iloc[:1], y=trace["y"].iloc[:1], mode="markers+text", text=["Ligne"],
                                 textposition="top center", showlegend=False, hoverinfo="skip",
                                 marker=dict(size=11, color="white", line=dict(color=ui.INK_2, width=2))))
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False, scaleanchor="x")
        ui.show(ui.style(fig, height=300, title="Le circuit, coloré par la vitesse"))
        repris = trace["repris_de"].iloc[0]
        st.caption("Tour le plus rapide de la course, positions OpenF1 non géoréférencées." if pd.isna(repris) else
                   f"OpenF1 n'a pas les positions de cette course : tracé et vitesse du tour le plus rapide de {repris:.0f}.")

now = laps[laps["lap_number"] == lap].sort_values("position")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Tour courant", f"{lap} / {int(race['total_laps'])}")
leader = now.iloc[0]["driver"] if len(now) else "inconnu"
c2.metric("En tête à la fin du tour", leader)
past = windows[windows["lap_from"] <= lap]
c3.metric("Neutralisations jusqu'ici", len(past), compte(past), delta_color="off")
temp = now["track_temp_c"].dropna()
rain = now["rain"].dropna()
c4.metric("Piste à ce tour", f"{ui.fmt(temp.median(), 1, '°C')}" if len(temp) else "non mesurée",
          "pluie signalée" if len(rain) and rain.max() == 1 else "pas de pluie signalée", delta_color="off")

st.subheader(f"Classement à la fin du tour {lap}")
arrets = ui.load("arrets", sk)
table = now[["position", "driver", "team", "gap_to_leader_s", "compound", "tyre_age"]].copy()
table["interval_s"] = table["gap_to_leader_s"].diff()
faits = arrets[arrets["lap_number"] <= lap].groupby("driver").size()
incertains = set(laps.loc[(laps["lap_number"] <= lap) & laps["compound"].isna() & laps["lap_time_s"].notna(), "driver"])
table["arrets"] = [f"{faits.get(d, 0)}{' ?' if d in incertains else ''}" for d in table["driver"]]
table["compound"] = table["compound"].fillna("UNKNOWN").map(ui.COMPOUND_LABEL)
table["position"] = table["position"].astype("Int64")
table["tyre_age"] = table["tyre_age"].astype("Int64")
# Texte plutôt que nombre : virgule décimale, et un tiret pour le leader (pas de voiture devant).
for col in ("gap_to_leader_s", "interval_s"):
    table[col] = table[col].map(lambda x: "-" if pd.isna(x) else ui.fmt(x, 1))
st.dataframe(
    table[["position", "driver", "team", "gap_to_leader_s", "interval_s", "compound", "tyre_age", "arrets"]],
    hide_index=True, width="stretch",
    column_config={
        "position": "Pos.", "driver": "Pilote", "team": "Écurie",
        "gap_to_leader_s": st.column_config.TextColumn("Écart au leader (s)"),
        "interval_s": st.column_config.TextColumn("Écart à la voiture devant (s)"),
        "compound": "Pneu", "tyre_age": "Âge du pneu (tours)", "arrets": "Arrêts",
    })
st.caption("Un pilote doublé apparaît avec un écart supérieur à un tour. Les pilotes qui ont abandonné "
           "avant ce tour ne figurent plus dans le tableau. Arrêts : changements de pneus, pas les simples passages dans la "
           "voie des stands ; « ? » si OpenF1 ne donne pas les pneus de tous ses tours.")

finish_order = results["driver"].tolist() or now["driver"].tolist()
chosen = st.multiselect("Pilotes à mettre en avant (3 au plus)", finish_order, default=finish_order[:2],
                        max_selections=3)
palette = ui.couleurs(sk, chosen)   # couleur de l'écurie, variante pointillée pour un coéquipier
shown = laps[laps["lap_number"] <= lap]


def lines(y: str, title: str, y_title: str, reverse: bool = False) -> go.Figure:
    fig = go.Figure()
    for drv, g in shown.groupby("driver"):
        if drv in palette:
            continue
        fig.add_trace(go.Scatter(x=g["lap_number"], y=g[y], mode="lines", line=dict(color=ui.CONTEXT_GREY, width=1),
                                 name=drv, showlegend=False, hovertemplate=f"{drv}<br>tour %{{x}}<br>%{{y}}<extra></extra>"))
    for drv in chosen:
        g = shown[shown["driver"] == drv]
        fig.add_trace(go.Scatter(x=g["lap_number"], y=g[y], mode="lines",
                                 line=dict(color=palette[drv][0], width=2.5, dash=palette[drv][1]),
                                 name=drv, hovertemplate=f"{drv}<br>tour %{{x}}<br>%{{y:.1f}}<extra></extra>"))
    ui.shade_neutralisations(fig, windows, max_lap=lap)
    fig.update_xaxes(title="Tour")
    fig.update_yaxes(title=y_title, autorange="reversed" if reverse else True)
    return ui.style(fig, title=title)


ui.show(lines("position", "Positions tour par tour", "Position", reverse=True))
ui.show(lines("gap_to_leader_s", "Écart au leader à la fin de chaque tour", "Secondes"))
repaired = laps[laps["timing_repaired"] == 1]
if len(repaired):
    st.caption("Heures de passage corrigées : OpenF1 publie pour "
               + join_and([f"{r.driver} au tour {r.lap_number}" for r in repaired.itertuples()])
               + " un début de tour incohérent avec les tours voisins (de 3 à 70 s d'écart sur ces courses). Je "
               "le remplace par le début du tour précédent plus sa durée ; sans cette correction, la position et "
               "l'écart de ces tours seraient faux. Détail sur la page Qualité des données.")
st.caption("Bandes grises : safety car, VSC ou drapeau rouge, reconstruits à partir des messages de la direction "
           "de course (code du moteur de stratégie). Leurs bornes sont exprimées en tours du leader.")
