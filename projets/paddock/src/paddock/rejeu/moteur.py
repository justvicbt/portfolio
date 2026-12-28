"""Moteur de rejeu : la course réelle d'un pilote, où seuls changent les effets de sa stratégie.

    tour rejoué = tour de référence + (pneus choisis - pneus de référence) + air sale + arrêt + duels

Sur le site, le tour de référence est le vrai tour, air sale et arrêt retirés. En prévision (coupe = dernier tour
connu), c'est la moyenne des derniers tours connus : rien de ce que le pilote a fait ensuite n'est lu.
Les rivaux gardent leur course réelle. Tout se calcule sur plusieurs tirages à la fois (une ligne par tirage).
"""
from dataclasses import dataclass, field
from itertools import combinations

import numpy as np

from .course import MIN_ARRETS, NEUTRE, PART_PLUIE, RATIO_LENT, RATIO_REPARATION, Course
from .modele import VOISINS, Modele, rythme_attendu, tours_lents, tours_normaux

TRAFIC_S = 1.5               # sous cet écart, air sale (même seuil que le socle)
DUEL_S = 1.0                 # sous cet écart, le dépassement se joue
ECART_BLOQUE_S = 0.5         # écart qui redonne la fréquence de dépassement observée dans un duel déjà engagé
ECART_PASSE_S = 0.1          # un dépassement que le rythme seul ne donnait pas : juste devant sur la ligne
ECART_FILE_S = 1.0
TOURS_REFERENCE = 8          # en prévision, tours connus qui donnent le rythme
MIN_REFERENCE = 3
TRAINS_MAX = 8
MARGE_AGE = 3
PERTE_MIN_S = 5.0            # en dessous, le train a changé sans arrêt mesurable
RATE_S = 5.0                 # au-delà de la perte médiane, hors pénalité, un arrêt sous drapeau vert est raté
EPS = 1e-6                   # les heures sont arrondies à la microseconde : le plan réel redonne la course exacte


@dataclass
class Transversaux:
    """Paramètres estimés sur les autres courses (calibration.py)."""
    air: float
    ratio_sc: float
    ratio_vsc: float
    tau: float
    duel: np.ndarray             # constante, avantage de rythme, écart, log de la durée du duel
    duel_cov: np.ndarray


@dataclass
class Parametres:
    modele: Modele
    pertes: np.ndarray           # surcoût de chaque arrêt mesuré sous drapeau vert (s)
    part_entree: float           # part de ce surcoût prise au tour d'entrée
    autres: Transversaux


@dataclass
class Tirages:
    """Une ligne par tirage ; central() donne la ligne unique du scénario central."""
    m: np.ndarray
    pertes: np.ndarray           # [tirage, train]
    aleas: np.ndarray            # [tirage, train] : écart de niveau d'un train par rapport au train de référence
    duel: np.ndarray
    hasard: np.ndarray           # [tirage, rival] : uniforme ; le rival est passé quand la survie du duel tombe dessous
    bruit: np.ndarray            # [tirage, tour] : prévision seulement ; colonne 0 pour le rythme de référence


def central(par: Parametres, n_rivaux: int, n_tours: int) -> Tirages:
    return Tirages(par.modele.m[None], np.full((1, TRAINS_MAX), np.median(par.pertes)), np.zeros((1, TRAINS_MAX)),
                   par.autres.duel[None], np.full((1, n_rivaux), 0.5), np.zeros((1, n_tours + 1)))


def tirer(par: Parametres, n_rivaux: int, n_tours: int, n: int, rng: np.random.Generator) -> Tirages:
    a = par.autres
    return Tirages(
        m=par.modele.tirer(rng.standard_normal((n, len(par.modele.estimes)))),
        pertes=rng.choice(par.pertes, (n, TRAINS_MAX)), aleas=a.tau * rng.standard_normal((n, TRAINS_MAX)),
        duel=a.duel + rng.standard_normal((n, len(a.duel))) @ np.linalg.cholesky(a.duel_cov).T,
        hasard=rng.random((n, n_rivaux)), bruit=rng.standard_normal((n, n_tours + 1)))


def train(plan, n: int) -> int:
    return sum(p[0] <= n for p in plan) - 1


def etat_pneu(plan, n: int) -> tuple[str, int]:
    debut, gomme, age = plan[train(plan, n)]
    return gomme, age + n - debut


def _ecart(passages: np.ndarray, t) -> np.ndarray:
    """Écart avec le dernier passage sur la ligne avant t, toutes voitures confondues (retardataires compris)."""
    i = np.searchsorted(passages, np.asarray(t) - EPS) - 1
    return np.where(i >= 0, t - passages[np.maximum(i, 0)], np.inf)


class Pilote:
    """Ce qui ne dépend pas du plan choisi : tours de référence, surcoût des vrais arrêts, fenêtres neutralisées."""

    def __init__(self, course: Course, pilote: str, mod: Modele, air: float, coupe: int | None = None,
                 fin: int | None = None, attendu: np.ndarray | None = None, penalites: bool = False):
        j = course.col(pilote)
        self.nom, self.course, self.mod, self.coupe = pilote, course, mod, coupe
        self.plan = course.plans[pilote]
        autres = np.arange(len(course.pilotes)) != j
        self.rivaux = [d for d in course.pilotes if d != pilote]
        self.T, duree = course.T[:, j].copy(), course.duree[:, j].copy()
        etat, normal = course.etat[:, j].copy(), tours_normaux(course)[:, j]
        self.fin = int(np.flatnonzero(np.isfinite(self.T)).max())
        if coupe is not None:        # plus rien du pilote après la coupe ; l'état de la piste vient des rivaux
            self.fin = min(fin or course.n_tours, course.n_tours)
            self.T[coupe + 1:], duree[coupe + 1:], normal[coupe + 1:] = np.nan, np.nan, False
            for n in range(coupe + 1, course.n_tours + 1):
                vus, nb = np.unique([e for e in course.etat[n, autres] if e], return_counts=True)
                etat[n] = vus[nb.argmax()]
        utiles = range(1 if coupe is None else coupe, self.fin + 1)
        if any(etat_pneu(self.plan, n)[0] not in mod.gommes for n in utiles):
            raise ValueError("une gomme de son plan n'a pas de pente estimée")
        self.duree, self.etat = duree, etat
        self.entrees = course.arrets(pilote)
        # Pénalités en temps, sur demande : purgées au tour d'entrée donné, ou ajoutées au temps final.
        self.penalites, self.purges, self.reste, self.restes = (), {}, 0.0, None
        if penalites:
            self.penalites, self.reste = course.penalites.get(pilote, ()), course.reste(pilote)
            for (_, s), e in zip(self.penalites, course.purges(pilote)):
                if e is not None:
                    self.purges[e] = self.purges.get(e, 0.0) + s
            self.restes = np.array([course.reste(d) for d in self.rivaux])
        self.TT, self.stands = course.T[:, autres], course.stands[:, autres]
        self.passages = np.sort(self.TT[np.isfinite(self.TT)])
        self.lents = tours_lents(course)[:, autres]
        self.tour_vert = float(np.nanmedian(np.where(course.propre, course.duree, np.nan)[:, autres]))
        self.attendu = (rythme_attendu(course, mod) if attendu is None else attendu)[:, autres]
        self.changements = np.zeros_like(self.TT, dtype=bool)
        for i, d in enumerate(self.rivaux):
            for n in course.arrets(d):
                self.changements[n, i] = True
        vide = np.where(self.stands[2:], np.nan, course.duree[2:, autres])
        self.champ = np.r_[np.nan, np.nan, [np.nanmedian(v) if np.isfinite(v).any() else np.nan for v in vide]]
        self._reference(normal, air)
        self.fenetres, n = [], 2
        while n <= self.fin:
            if etat[n] in NEUTRE:
                a = n
                while n < self.fin and etat[n + 1] in NEUTRE:
                    n += 1
                self.fenetres.append((a, n))
            n += 1

    def _reference(self, normal: np.ndarray, air: float) -> None:
        mod, tours = self.mod, np.arange(self.fin + 1)
        self.X_reel = np.array([mod.ligne(*etat_pneu(self.plan, max(n, 1)), n) for n in tours])
        ici = np.flatnonzero(normal[:self.fin + 1] & np.isfinite(self.X_reel).all(axis=1))
        vrai = np.full(self.fin + 1, np.nan)
        vrai[ici] = self.duree[ici] - air * (self.ecart(self.T[ici - 1]) < TRAFIC_S - EPS)
        nu = vrai - self.X_reel @ mod.m
        if self.coupe is None:
            self.base, self.X_ref = vrai, self.X_reel
            for n in range(2, self.fin + 1):
                if np.isnan(vrai[n]):
                    v = nu[max(n - VOISINS, 0):n + VOISINS + 1]
                    self.base[n] = np.nanmedian(v if np.isfinite(v).any() else nu) + self.X_reel[n] @ mod.m
            self.niveau = mod.niveaux.get(self.nom, np.nanmedian(nu))
            self.train_ref = [(train(self.plan, max(n, 1)), etat_pneu(self.plan, max(n, 1))[0]) for n in tours]
            self.bruit = 0.0
        else:
            if len(ici):
                ici = ici[self.duree[ici] <= RATIO_LENT * np.median(self.duree[ici])][-TOURS_REFERENCE:]
            if len(ici) < MIN_REFERENCE:
                raise ValueError("trop peu de tours connus avant l'arrêt")
            self.base = np.full(self.fin + 1, vrai[ici].mean())
            self.X_ref = np.tile(self.X_reel[ici].mean(axis=0), (self.fin + 1, 1))
            self.niveau = nu[ici].mean()
            self.train_ref = [(train(self.plan, self.coupe), etat_pneu(self.plan, self.coupe)[0])] * (self.fin + 1)
            self.bruit, self.n_reference = mod.bruit, len(ici)
        self.surcout = {}
        for n in {k + i for k in self.entrees for i in (0, 1)}:
            if 2 <= n <= self.fin and np.isfinite(self.duree[n]) and self.etat[n] not in (*NEUTRE, "VSC"):
                self.surcout[n] = self.duree[n] - self.base[n]

    def ecart(self, t: np.ndarray) -> np.ndarray:
        return _ecart(self.passages, t)


@dataclass
class Rates:
    """Ce que les vrais arrêts ratés changent au plan choisi. Par défaut, rien : la validation ne s'en sert pas."""
    refaits: set[int] = field(default_factory=set)            # arrêts gardés à leur tour, mais refaits à la perte normale
    ajouts: dict[int, float] = field(default_factory=dict)    # tour d'entrée choisi -> secondes perdues en plus
    disparus: dict[int, float] = field(default_factory=dict)  # vrais arrêts supprimés, avec leur surcoût


def arrets_rates(p: Pilote, par: Parametres) -> dict[int, float]:
    """Vrais arrêts ratés sous drapeau vert : tour d'entrée -> secondes perdues au-delà de la perte médiane."""
    en_plus = {e: p.surcout[e] + p.surcout[e + 1] - p.purges.get(e, 0.0) - float(np.median(par.pertes))
               for e in sorted(p.entrees) if e in p.surcout and e + 1 in p.surcout}
    return {e: s for e, s in en_plus.items() if s > RATE_S}


def apparier(vrais: list[int], choisis: list[int]) -> dict[int, int]:
    """Vrai arrêt -> arrêt choisi. Même nombre d'arrêts : même rang. Sinon, dans l'ordre, au plus près."""
    k = min(len(vrais), len(choisis))
    paires = [list(zip(v, c)) for v in combinations(vrais, k) for c in combinations(choisis, k)]
    return dict(min(paires, key=lambda q: sum(abs(v - c) for v, c in q)))


def suivre_rates(p: Pilote, par: Parametres, plan, normal: bool = False) -> Rates:
    """Le surcoût d'un arrêt raté suit cet arrêt quand on le déplace. normal : on le retire, l'arrêt coûte la perte normale."""
    rates, choisis = arrets_rates(p, par), [q[0] - 1 for q in plan[1:]]
    paires = apparier(sorted(p.entrees), choisis)
    suivis = {} if normal else {paires[e]: s for e, s in rates.items() if e in paires}
    return Rates({e for e, s in rates.items() if e in choisis and suivis.get(e) != s},
                 # Sous drapeau rouge, la voiture est déjà arrêtée : un changement lent ne coûte rien.
                 {e: s for e, s in suivis.items() if rates.get(e) != s and p.etat[e] != "RED"},
                 {e: s for e, s in rates.items() if e not in paires})


def arrets_mesures(course: Course, mod: Modele, air: float) -> list[tuple[str, float, float]]:
    """(pilote, surcoût du tour d'entrée, surcoût du tour de sortie) de chaque arrêt sous drapeau vert.

    Un arrêt compte si les gommes d'avant et d'après sont estimées, quelles que soient les autres gommes du pilote."""
    normal, passages, out = tours_normaux(course), np.sort(course.T[np.isfinite(course.T)]), []
    for j, d in enumerate(course.pilotes):
        for (debut, *_), (suite, *_) in zip(course.plans[d], course.plans[d][1:]):
            n = suite - 1
            voisins = [k for k in range(max(debut, n - VOISINS), min(n + VOISINS + 2, course.n_tours + 1)) if normal[k, j]]
            if n < 2 or n >= course.n_tours or not course.etat[n, j] == course.etat[n + 1, j] == "GREEN":
                continue
            X = {k: mod.ligne(*etat_pneu(course.plans[d], k), k) @ mod.m for k in (*voisins, n, n + 1)}
            nu = [course.duree[k, j] - air * (_ecart(passages, course.T[k - 1, j]) < TRAFIC_S - EPS) - X[k] for k in voisins]
            if len(nu) < MIN_REFERENCE or not np.isfinite([*nu, *X.values()]).all():
                continue
            entree, sortie = (course.duree[k, j] - np.median(nu) - X[k] for k in (n, n + 1))
            if entree + sortie > PERTE_MIN_S:
                out.append((d, entree, sortie))
    return out


def pertes_aux_stands(course: Course, mod: Modele, air: float, sans: tuple[str, ...] = ()) -> tuple[np.ndarray, float]:
    """Perte de chaque changement de pneus, réparations exclues, et part médiane prise au tour d'entrée."""
    a = np.array([(e, s) for d, e, s in arrets_mesures(course, mod, air) if d not in sans]).reshape(-1, 2)
    pertes = a.sum(axis=1)
    if not len(a):
        return pertes, 0.5
    garde = pertes <= RATIO_REPARATION * np.median(pertes)
    return pertes[garde], float(np.clip(np.median(a[garde, 0] / pertes[garde]), 0, 1))


def confiance(course: Course, mod: Modele | None, n_pertes: int, emprunt: bool = False) -> tuple[str, str | None]:
    """(solide, fragile ou indisponible, raison)."""
    if course.pluie > PART_PLUIE:
        return "indisponible", "course en partie sous la pluie"
    if mod is None:
        return "indisponible", "l'usure des pneus n'est pas estimable"
    if len(mod.gommes) < 2:
        return "indisponible", "une seule gomme a une usure estimée"
    if (mod.pentes <= 0).any():
        return "indisponible", "une gomme semble rajeunir (pente négative)"
    if n_pertes < MIN_ARRETS:
        return "indisponible", f"{n_pertes} arrêts mesurés sous drapeau vert, il en faut {MIN_ARRETS}"
    if emprunt:
        return "fragile", "perte aux stands reprise de l'autre saison"
    if (mod.ic_bas <= 0).any():
        return "fragile", "l'usure d'une gomme au moins n'est pas significative"
    return "solide", None


def refus(course: Course, plan: list[tuple[int, str, int]], gommes: list[str]) -> str | None:
    """Pourquoi un plan choisi n'est pas rejouable, ou None."""
    debuts = [p[0] for p in plan]
    if debuts != sorted(set(debuts)) or debuts[0] != 1 or debuts[-1] > course.n_tours or len(plan) > TRAINS_MAX:
        return "les tours d'arrêt ne se suivent pas"
    for (debut, gomme, age), suivant in zip(plan, debuts[1:] + [course.n_tours + 1]):
        if gomme not in gommes:
            return f"l'usure de la gomme {gomme} n'est pas estimée sur cette course"
        vu = np.nanmax(course.age[course.gomme == gomme])
        if age + suivant - 1 - debut > vu + MARGE_AGE:
            return f"relais trop long : personne n'a dépassé {vu:.0f} tours en {gomme} ce jour-là"
    if len({p[1] for p in plan}) < 2:
        return "le règlement impose deux gommes différentes"
    if (course.circuit, course.annee) == ("Monte Carlo", 2025) and len(plan) < 3:
        return "Monaco 2025 imposait trois trains de pneus"
    return None


def rejouer(p: Pilote, par: Parametres, plan, tir: Tirages, forcer: bool = False, duels: bool = True,
            file=None, purge=None, rates: Rates | None = None) -> np.ndarray:
    """Heures de passage [tirage, tour] avec le plan choisi. forcer : tout recalculer, même le plan réel.
    duels=False : on dépasse librement (repère de la validation). file : la file derrière la safety car de la version 2
    (moteur_v2.py) ; par défaut, celle de la version 1. purge : ses pénalités en temps, sinon aucune. rates : ses arrêts
    ratés ; par défaut, un arrêt déplacé coûte la perte normale."""
    fin, n_tir, rates = p.fin, len(tir.m), rates or Rates()
    entrees = {q[0] - 1 for q in plan[1:]}
    gardes = (p.entrees & entrees) - rates.refaits if p.coupe is None else set()
    T = np.tile(p.T[:fin + 1], (n_tir, 1))
    if p.coupe is not None:
        premier = p.coupe + 1
    else:
        premier = 2 if forcer else next((n for n in range(2, fin + 1) if etat_pneu(plan, n) != etat_pneu(p.plan, n)
                                         or (n in entrees) != (n in p.entrees) or n in rates.refaits), None)
    if purge:
        purge.debut(premier or fin + 1)
    if premier is None:
        return T
    trains = [train(plan, n) for n in range(1, fin + 1)]
    X = np.array([p.X_reel[0]] + [p.mod.ligne(*etat_pneu(plan, n), n) for n in range(1, fin + 1)])
    pneus = (X - p.X_ref[:fin + 1]) @ tir.m.T
    niveau_pneu = X[:, :-1] @ p.mod.m[:-1]
    lutte, perte = _Duels(p, tir, premier) if duels else None, float(np.median(par.pertes))
    t, n = T[:, premier - 1].copy(), premier
    while n <= fin:
        fenetre = next((f for f in p.fenetres if f[0] <= n <= f[1]), None)
        if fenetre:
            entree = t if fenetre[0] == n else np.full(n_tir, p.T[fenetre[0] - 1])
            if file:
                T[:, n:fenetre[1] + 1] = file(p, par, tir, fenetre[0], min(fenetre[1], fin), entree, entrees, plan,
                                                  purge, rates.ajouts)[:, n - fenetre[0]:]
            for x in range(n, min(fenetre[1], fin) + 1) if not file else ():
                T[:, x] = _dans_la_file(p, par, tir, fenetre[0], x, entree, entrees, plan)
            t, n = T[:, min(fenetre[1], fin)].copy(), fenetre[1] + 1
            if lutte:
                lutte.oublier()
            continue
        k, vsc, reel = trains[n - 1], p.etat[n] == "VSC", p.coupe is None
        alea = tir.aleas[:, k] if (k, etat_pneu(plan, n)[0]) != p.train_ref[n] else 0.0
        arret = n in entrees or n - 1 in entrees
        if vsc:          # chaque voiture subit une durée de VSC différente : on part de son propre tour s'il est connu
            x = np.full(n_tir, p.duree[n] if reel else p.champ[n])
        else:
            x = p.base[n] + pneus[n] + alea
            if not arret:
                x = x + par.autres.air * (p.ecart(t) < TRAFIC_S - EPS)
                if p.bruit:
                    x += p.bruit * (tir.bruit[:, n] + tir.bruit[:, 0] / np.sqrt(p.n_reference))
        for e, part in ((n, par.part_entree), (n - 1, 1 - par.part_entree)):
            if vsc and reel and e in p.entrees:
                if e not in entrees:
                    x = x - perte * part * par.autres.ratio_vsc
            elif e in entrees:
                if e in gardes:
                    x = x + p.surcout[n]
                else:
                    x = x + tir.pertes[:, train(plan, e) + 1] * part * (par.autres.ratio_vsc if vsc else 1.0)
            if e in rates.ajouts:
                x = x + rates.ajouts[e] * part
        if purge:
            if n in entrees:
                purge.purger(n, t + x)
            x = x + purge.surcout(n, vsc, gardes)
        libre = t + x
        if lutte and not vsc and not arret:
            libre = lutte.jouer(n, t, libre, p.niveau + niveau_pneu[n] + alea)
        t = np.round(libre, 6)
        T[:, n] = t
        n += 1
    return T


class _Duels:
    """Dépassements : la chance de passer s'use tour après tour, et le rival cède quand la survie du duel tombe
    sous un nombre uniforme tiré une fois par rival (0,5 dans le scénario central)."""

    def __init__(self, p: Pilote, tir: Tirages, premier: int):
        self.p, self.tir = p, tir
        self.survie = np.ones((len(tir.m), p.TT.shape[1]))
        self.duree = np.zeros_like(self.survie)
        for n in range(2, premier):          # un duel déjà engagé au moment où la course diverge continue
            ecart = p.T[n - 1] - p.TT[n - 1]
            self.duree = np.where((ecart > 0) & (ecart < DUEL_S) & (p.etat[n] not in NEUTRE), self.duree + 1, 0)

    def oublier(self) -> None:
        self.survie[:], self.duree[:] = 1, 0

    def jouer(self, n: int, t: np.ndarray, libre: np.ndarray, rythme) -> np.ndarray:
        """Heure à la fin du tour n : libre, sauf rival qu'on ne passe pas ou qu'on passe de justesse."""
        p, avant, apres = self.p, self.p.TT[n - 1], self.p.TT[n]
        ecart = t[:, None] - avant
        proche = (ecart > 0) & (ecart < DUEL_S)
        self.duree = np.where(proche, self.duree + 1, 0)
        croise = (ecart > 0) & (apres > libre[:, None])
        if p.coupe is None:                  # la réalité a déjà répondu : passé, ou resté derrière à ce rythme
            croise &= ~((avant < p.T[n - 1]) & (apres > p.T[n]))
            proche &= ~((avant < p.T[n - 1]) & (p.T[n - 1] - avant < DUEL_S))
        enjeu = (croise | proche) & np.isfinite(apres) & ~p.stands[n] & ~p.lents[n]
        if not enjeu.any():
            return libre
        c = self.tir.duel
        avantage = np.nan_to_num(p.attendu[n] - np.broadcast_to(rythme, len(t))[:, None])
        z = (c[:, [0]] + c[:, [1]] * avantage + c[:, [2]] * np.clip(ecart, 0, DUEL_S)
             + c[:, [3]] * np.log(np.maximum(self.duree, 1)))
        survie = self.survie / (1 + np.exp(z))
        # Du plus proche au plus loin : on s'arrête au premier rival qui résiste.
        mur = np.where(enjeu & (survie >= self.tir.hasard), ecart, np.inf)
        i = mur.argmin(axis=1)
        bloque = np.isfinite(mur.min(axis=1))
        passe = enjeu & (ecart < mur.min(axis=1)[:, None])
        self.survie = np.where(passe, 1.0, self.survie)
        self.survie[bloque, i[bloque]] = survie[bloque, i[bloque]]
        out = np.minimum(libre, np.where(passe, apres - ECART_PASSE_S, np.inf).min(axis=1))
        return np.where(bloque, np.maximum(out, apres[i] + ECART_BLOQUE_S), out)


def _cout_neutralise(p: Pilote, par: Parametres, a: int, x: int, entree: np.ndarray) -> np.ndarray:
    """Temps perdu aux stands entre les tours a et x d'une fenêtre, en part d'une perte normale ; entree[tour, voiture]."""
    ratio = np.array([par.autres.ratio_sc if p.etat[n] == "SC" else 0.0 for n in range(a, x + 1)])[:, None]
    return (ratio * (par.part_entree * entree[a:x + 1] + (1 - par.part_entree) * entree[a - 1:x])).sum(axis=0)


def _dans_la_file(p: Pilote, par: Parametres, tir: Tirages, a: int, x: int, t: np.ndarray, entrees: set, plan) -> np.ndarray:
    """Safety car ou drapeau rouge ouvert au tour a : seule compte la place, écarts d'avant plus arrêts faits dedans."""
    perte = float(np.median(par.pertes))
    rivaux = p.TT[a - 1] + perte * _cout_neutralise(p, par, a, x, p.changements)
    en_course = np.isfinite(p.TT[x])

    def rang(depart, tours, pertes):
        cout = depart
        for e in tours:
            un = np.zeros((p.fin + 2, 1))
            un[e] = 1
            cout = cout + pertes(e) * _cout_neutralise(p, par, a, x, un)[0]
        return ((rivaux < np.asarray(cout)[:, None]) & en_course).sum(axis=1)

    dedans = {e for e in entrees if a - 1 <= e <= x}
    garde = set() if p.coupe is not None else p.entrees       # un arrêt inchangé garde le même coût des deux côtés
    rangs = rang(t, dedans, lambda e: perte if e in garde else tir.pertes[:, train(plan, e) + 1])
    file = np.sort(p.TT[x][en_course])
    if p.coupe is None:
        avant = rang(np.array([p.T[a - 1]]), {e for e in p.entrees if a - 1 <= e <= x}, lambda e: perte)[0]
        ecart = rangs - avant
        rangs = np.clip((file < p.T[x]).sum() + ecart, 0, len(file))
    bornes = np.r_[file[0] - 2 * ECART_FILE_S, file, np.inf]
    place = np.where(rangs == 0, file[0] - ECART_FILE_S,
                     bornes[rangs] + np.minimum(ECART_FILE_S, (bornes[rangs + 1] - bornes[rangs]) / 2))
    return place if p.coupe is not None else np.where(ecart == 0, p.T[x], place)


def places(p: Pilote, t: np.ndarray, n: int | None = None, reste: float | np.ndarray = 0.0) -> np.ndarray:
    """Place à la fin du tour n (l'arrivée par défaut). À l'arrivée, si le pilote a été préparé avec les pénalités, celles
    qui n'ont pas été purgées s'ajoutent aux temps ; reste : les siennes. Entre deux pilotes qui n'ont pas couru le même
    nombre de tours, elles ne changent rien."""
    n = n or p.fin
    rivaux = p.TT[n]
    if p.restes is not None and p.coupe is None and n == p.fin:
        dernier = np.isfinite(p.TT[n + 1:]).sum(axis=0) == 0
        devant = np.where(dernier, rivaux + p.restes < (t + reste)[:, None], rivaux < t[:, None])
        return 1 + devant[:, [d in p.course.classes for d in p.rivaux]].sum(axis=1)
    if p.coupe is None and n == p.fin:       # un rival qui abandonne ensuite ne compte pas à l'arrivée
        rivaux = rivaux[[d in p.course.classes for d in p.rivaux]]
    return 1 + (rivaux[np.isfinite(rivaux)] < t[:, None]).sum(axis=1)


def tours_courus(p: Pilote, T: np.ndarray) -> np.ndarray:
    """Tours bouclés par chaque tirage. La course d'un pilote s'arrête à son premier passage sur la ligne après l'arrivée du
    premier : trop lent, il perd un tour ; assez rapide, il en court un de plus que dans la vraie course (fin + 1)."""
    apres = T[:, :p.fin + 1] >= np.nanmin(p.TT[p.course.n_tours])
    return np.where(apres.any(axis=1), apres.argmax(axis=1), min(p.fin + 1, p.course.n_tours))


def arrivee(p: Pilote, T: np.ndarray, reste: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(tours courus, place à l'arrivée) de chaque tirage : le plus de tours, puis le temps, pénalités comprises."""
    tours, out = tours_courus(p, T), places(p, T[:, p.fin], reste=reste)
    en_course = np.array([d in p.course.classes for d in p.rivaux])
    derniers = np.array([np.flatnonzero(np.isfinite(t)).max(initial=0) for t in p.TT.T])
    for n in set(tours.tolist()) - {p.fin}:
        ici, k = tours == n, min(n, p.fin)
        t = T[ici, k][:, None]
        devant = np.where(derniers == k, (k == n) & (p.TT[k] + p.restes < t + reste[ici][:, None]), p.TT[k] < t)
        out[ici] = 1 + (devant & en_course).sum(axis=1)
    return tours, out
