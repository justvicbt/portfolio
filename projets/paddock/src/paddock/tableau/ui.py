"""Éléments communs aux pages ; chaque page appelle sidebar() et fonctionne donc seule (tests AppTest)."""
import html
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from paddock.socle.couleurs import COULEUR_GOMME, couleurs_pilotes
from paddock.socle.db import copie

from . import data, text
from .config import CIRCUIT_LABEL, db_path, get_engine

# Mêmes couleurs de gommes que les figures (socle.couleurs).
COMPOUND_COLOR = COULEUR_GOMME
COMPOUND_LABEL = {"SOFT": "Tendre", "MEDIUM": "Medium", "HARD": "Dur", "INTERMEDIATE": "Intermédiaire",
                  "WET": "Pluie", "UNKNOWN": "Inconnu"}
DUEL_COLOR = ("#2a78d6", "#eb6834")
CONTEXT_GREY = "#c3c2b7"
INK_2 = "#52514e"
NEUTRAL_FILL = {"SC": "rgba(137,135,129,0.22)", "VSC": "rgba(137,135,129,0.12)", "RED": "rgba(227,73,72,0.15)"}
NEUTRAL_LABEL = {"SC": "Safety car", "VSC": "VSC", "RED": "Drapeau rouge"}
# Thème sombre : les couleurs pensées pour le fond clair deviennent leur équivalent sur fond sombre (.streamlit).
SOMBRE = {INK_2: "#b9b7b0", CONTEXT_GREY: "#4d4f58", "white": "#15161c"}


@st.cache_resource
def engine(path: str):
    return get_engine()


# Les calculs repris des autres modules supposent une saison et une course par circuit :
# chaque page lit une copie en mémoire de la seule course affichée.
# shortcut: une course rechargée pendant que le tableau tourne reste en cache, relancer le tableau pour la voir.
@st.cache_resource(show_spinner="Lecture de la course...")
def race_engine(path: str, sk: int):
    return copie([sk], source=Path(path))


# Le chemin de la base fait partie de la clé de cache : les tests utilisent une base séparée.
@st.cache_data(show_spinner=False)
def cached(name: str, path: str, sk: int, *args):
    return getattr(data, name)(race_engine(path, sk), sk, *args)


def load(name: str, sk: int, *args):
    return cached(name, str(db_path()), sk, *args)


def sidebar() -> tuple[pd.Series, int] | tuple[None, None]:
    """Sélection de la course et du tour courant, partagée par toutes les pages."""
    if not db_path().exists():
        st.error("Base absente. Chargez des courses (`python -m paddock charger`), "
                 "puis lancez `python -m paddock tableau` (voir le README).")
        st.stop()
    sessions = data.sessions(engine(str(db_path())))   # sans cache : une course chargée apparaît aussitôt
    if sessions.empty:
        st.error("La base ne contient aucune course. Chargez-les avec `python -m paddock charger`, "
                 "puis relancez `python -m paddock tableau`.")
        st.stop()
    with st.sidebar:
        st.caption("Rejeu d'une course passée, données OpenF1. Pas de temps réel.")
        years = sorted(sessions["year"].unique(), reverse=True)
        year = st.selectbox("Saison", years, key="saison")
        races = sessions[sessions["year"] == year].set_index("session_key")
        labels = {sk: f"{CIRCUIT_LABEL.get(r.circuit, r.circuit)}, {r.date_start[:10]}" for sk, r in races.iterrows()}
        sk = st.selectbox("Course", list(labels), index=len(labels) - 1, format_func=labels.get, key="course")
        race = races.loc[sk].copy()
        total = int(race["total_laps"])
        lap = st.slider("Tour courant", 1, total, total, key=f"lap_{sk}",
                        help="Les vues s'arrêtent à ce tour. Les modèles, eux, sont estimés sur toute la course.")
    race["session_key"] = sk
    return race, lap


def insufficient(what: str, reason: str) -> None:
    st.info(f"Données insuffisantes pour {what} : {reason}. Pas d'enseignement affiché.")


def fmt(x: float, digits: int = 1, unit: str = "", signed: bool = False) -> str:
    """Nombre à la française : virgule décimale, espace avant l'unité."""
    return f"{text.num(x, digits, signed)} {unit}".strip()


def shade_neutralisations(fig: go.Figure, windows: pd.DataFrame, x: str = "lap", max_lap: int | None = None) -> None:
    """Bandes grises pour SC / VSC / drapeau rouge, sur un axe en tours ou en heures."""
    for w in windows.itertuples():
        if x == "lap":
            if max_lap is not None and w.lap_from > max_lap:
                continue
            x0, x1 = w.lap_from - 0.5, w.lap_to + 0.5
        else:
            x0, x1 = w.start, w.end
        fig.add_vrect(x0=x0, x1=x1, fillcolor=NEUTRAL_FILL[w.status], line_width=0, layer="below",
                      annotation_text=NEUTRAL_LABEL[w.status], annotation_position="top left",
                      annotation_font_size=10, annotation_font_color=INK_2)


TITLE_BAND_PX = 34
LEGEND_BAND_PX = 56   # place pour une légende sur deux lignes, sous le titre


def style(fig: go.Figure, height: int = 380, title: str | None = None, **layout) -> go.Figure:
    """Mise en page commune ; avec un titre, la légende passe dans une bande réservée sous le titre."""
    fig.update_layout(separators=", ")   # virgule décimale et espace pour les milliers, axes et infobulles
    if title is None:
        fig.update_layout(height=height, margin=dict(l=10, r=10, t=40, b=10), hovermode="closest",
                          legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0), **layout)
        return fig
    # Plotly n'affiche la légende qu'à partir de deux séries nommées : sinon, pas de bande à réserver.
    named = [t for t in fig.data if t.name and t.showlegend is not False]
    has_legend = len(named) >= 2 or any(t.showlegend for t in fig.data)
    top = TITLE_BAND_PX + (LEGEND_BAND_PX if has_legend else 6)
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=top, b=10), hovermode="closest",
        title=dict(text=title, x=0, xanchor="left", xref="container", y=1, yanchor="top", yref="container",
                   pad=dict(t=8, l=10)),
        legend=dict(orientation="h", x=0, xanchor="left", y=1 - TITLE_BAND_PX / height, yanchor="top",
                    yref="container"),
        **layout)
    return fig


def sombre() -> bool:
    theme = getattr(st.context, "theme", None)
    return getattr(theme, "type", None) == "dark"


def show(fig: go.Figure) -> None:
    if sombre():
        texte = fig.to_json()
        for clair, fonce in SOMBRE.items():
            texte = texte.replace(f'"{clair}"', f'"{fonce}"')
        fig = go.Figure(json.loads(texte))
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False})


def cartes(items: list[tuple[str, str, str, str | None]]) -> None:
    """Cartes de résumé, deux par ligne : (titre, valeur, détail, couleur du liseré ou None)."""
    blocs = "".join(
        f'<div style="border-left:4px solid {c or "#898781"};padding:6px 12px;border-radius:4px;'
        f'background:rgba(127,127,127,0.08)"><div style="font-size:0.8rem;opacity:0.7">{html.escape(t)}</div>'
        f'<div style="font-size:1.45rem;font-weight:600;line-height:1.3">{html.escape(v)}</div>'
        f'<div style="font-size:0.85rem;opacity:0.75">{html.escape(d)}</div></div>' for t, v, d, c in items)
    st.markdown(f'<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:10px">{blocs}</div>',
                unsafe_allow_html=True)


def couleurs(sk: int, pilotes) -> dict[str, tuple[str, str]]:
    """(couleur, trait) de chaque pilote : son écurie, ou une variante pointillée si elle se confond avec une autre."""
    return couleurs_pilotes(list(pilotes), load("team_colours", sk))


# cache_resource plutôt que cache_data : les résultats statsmodels ne se copient pas bien.

@st.cache_resource(show_spinner="Estimation du modèle de dégradation...")
def degradation(path: str, sk: int, trend: bool = False):
    from .analysis import degradation as fit
    return fit(load("clean_laps", sk), trend)


@st.cache_resource(show_spinner="Simulation des stratégies (moteur de stratégie)...")
def stop_windows(path: str, sk: int, pit_loss_s: float):
    from .strategy import stop_windows as run
    verdict = degradation(path, sk)
    return run(verdict.value[0], pit_loss_s)


@st.cache_resource(show_spinner="Paramètres du simulateur d'undercut...")
def undercut_params(path: str, sk: int):
    """Paramètres du circuit (code de Risque d'undercut F1, sur cette course) et de saison (ses CSV versionnés)."""
    from paddock.undercut.params import circuit_params, load_season, typical_duel

    from .strategy import season_params_from_p2
    season = load_season(race_engine(path, sk))
    circuit = season.sessions["circuit"].iloc[0]
    first = int(season.laps["lap_number"].min())
    if first > 1:   # Miami 2025 : OpenF1 commence au tour 25
        return None, None, None, (f"{text.plural(first - 1, 'tour manque', 'tours manquent')} au début de la course "
                                  "dans les données OpenF1, l'âge des pneus au départ est inconnu")
    try:
        cp = circuit_params(season, circuit)
    except (ValueError, IndexError) as exc:
        return None, None, None, str(exc)
    return cp, typical_duel(season, cp), season_params_from_p2(), None


def thousands(n: int) -> str:
    return f"{n:,}".replace(",", " ")
