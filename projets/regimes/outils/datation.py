"""Datation des marchés haussiers et baissiers de Pagan et Sossounov (2003, annexe B), sur des prix MENSUELS.

    from outils.datation import dater, prix_mensuels
    tournants = dater(prix_mensuels(clotures_journalieres))   # [(date, "P" ou "C"), ...]

Texte intégral lu le 21/12/2026 (fiche docs/fiches/2003_pagan_marches-baissiers.md). Aucun lissage. Règles :
  1. candidats : pic (creux) = plus haut (bas) logarithme du prix dans une fenêtre de 8 mois de chaque côté ;
     alternance imposée (le plus haut de plusieurs pics de suite, le plus bas de plusieurs creux) ;
  2. censures, en rétablissant l'alternance après chacune :
     a. aucun tournant à moins de 6 mois du début ou de la fin de la série ;
     b. extrémités : le premier (dernier) pic est retiré s'il existe un prix plus haut avant (après) lui ; de même
        pour les creux avec un prix plus bas ;
     c. cycles (pic à pic ou creux à creux) de moins de 16 mois : le plus bas des deux pics (le plus haut des deux
        creux) est retiré ;
     d. phases de moins de 4 mois retirées (leurs deux bouts), sauf si la phase monte de plus de 20 % ou baisse de
        plus de 20 %.
Choix déclaré : la section 2 parle d'une chute de 20 % « en un seul mois », l'annexe B d'une variation de la phase
de plus de 20 % ; on suit l'annexe B, la procédure formelle.

DATATION EX POST (fenêtre centrée) : pour décrire le passé, jamais pour décider en ligne.
"""
import numpy as np
import pandas as pd

FENETRE, BORD, CYCLE_MIN, PHASE_MIN = 8, 6, 16, 4
HAUSSE, BAISSE = np.log(1.2), np.log(0.8)


def prix_mensuels(clotures: pd.Series) -> pd.Series:
    """Dernier prix de chaque mois."""
    return clotures.dropna().resample("ME").last().dropna()


def _alterner(t: list[tuple[int, str]], lp: np.ndarray) -> list[tuple[int, str]]:
    """Deux pics de suite : garder le plus haut ; deux creux : le plus bas."""
    out: list[tuple[int, str]] = []
    for i, k in sorted(t):
        if out and out[-1][1] == k:
            j = out[-1][0]
            if (k == "P" and lp[i] > lp[j]) or (k == "C" and lp[i] < lp[j]):
                out[-1] = (i, k)
        else:
            out.append((i, k))
    return out


def _candidats(lp: np.ndarray) -> list[tuple[int, str]]:
    t = []
    for i in range(len(lp)):
        fen = lp[max(0, i - FENETRE): i + FENETRE + 1]
        if lp[i] == fen.max():
            t.append((i, "P"))
        elif lp[i] == fen.min():
            t.append((i, "C"))
    return t


def _bords(t, lp, n):
    t = [(i, k) for i, k in t if BORD <= i < n - BORD]
    t = _alterner(t, lp)
    while t:                                              # première extrémité
        i, k = t[0]
        if (k == "P" and lp[:i].max(initial=-np.inf) > lp[i]) or (k == "C" and lp[:i].min(initial=np.inf) < lp[i]):
            t = t[1:]
        else:
            break
    while t:                                              # dernière extrémité
        i, k = t[-1]
        if (k == "P" and lp[i + 1:].max(initial=-np.inf) > lp[i]) or (k == "C" and lp[i + 1:].min(initial=np.inf) < lp[i]):
            t = t[:-1]
        else:
            break
    return _alterner(t, lp)


def _cycles(t, lp):
    """Retire un tournant par passage tant qu'un cycle fait moins de CYCLE_MIN mois."""
    while True:
        for a in range(len(t) - 2):
            (i, k), (j, _) = t[a], t[a + 2]
            if j - i < CYCLE_MIN:
                plus_faible = a if ((k == "P" and lp[i] < lp[j]) or (k == "C" and lp[i] > lp[j])) else a + 2
                t = _alterner(t[:plus_faible] + t[plus_faible + 1:], lp)
                break
        else:
            return t


def _phases(t, lp):
    while True:
        for a in range(len(t) - 1):
            (i, _), (j, _) = t[a], t[a + 1]
            variation = lp[j] - lp[i]
            if j - i < PHASE_MIN and BAISSE < variation < HAUSSE:
                t = _alterner(t[:a] + t[a + 2:], lp)
                break
        else:
            return t


def dater(prix: pd.Series) -> list[tuple[pd.Timestamp, str]]:
    """Tournants finaux [(date, 'P' pic ou 'C' creux)] d'une série de prix mensuels."""
    lp = np.log(prix.to_numpy(dtype=float))
    n = len(lp)
    t = _alterner(_candidats(lp), lp)
    precedent = None
    while t != precedent:                                 # censures répétées jusqu'à stabilité
        precedent = t
        t = _phases(_cycles(_bords(t, lp, n), lp), lp)
    return [(prix.index[i], k) for i, k in t]


def baisses(tournants: list[tuple[pd.Timestamp, str]]) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """Marchés baissiers complets (pic, creux suivant)."""
    return [(a[0], b[0]) for a, b in zip(tournants, tournants[1:]) if a[1] == "P" and b[1] == "C"]
