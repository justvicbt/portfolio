"""Expérience 8 — Le harnais anti-anticipation détecte-t-il les fuites ? (H46, piste P3, Plan D)

    python -m experiences.e08_harnais

Protocole préenregistré : docs/protocoles/E08_harnais_troncature.md (commit 2f593fd).

Corpus contrôlé de 15 cas (10 avec fuite, 5 propres) × 20 graines, passé à la version durcie de
l'outil (outils/anticipation.py : toutes les dates ou dates régulières, troncature + 4 perturbations
du futur) et à la version minimale (troncature, 30 dates au hasard). Puis 4 dépôts GitHub réels,
reproduits sans exécuter leur code. Aucune performance n'est calculée : seuls des signaux sont comparés.
"""
import time

import numpy as np
import pandas as pd
from hmmlearn.hmm import GaussianHMM
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from experiences.e00_anticipation import (DEBUT_TEST, DEBUT_TRAIN, FIN_TEST, FIN_TRAIN, SORTIE, hmm_ajuste,
                                          hmm_filtre, jm_ajuste, standardiser, variables)
from experiences.e04_reference import charger_prix, poids_vol, regle_200
from outils.anticipation import verifier_anticipation, verifier_minimal

N_GRAINES = 20
N_SIMULE, CHAUFFE_SIMULE = 700, 250          # 450 dates testables ≤ 500 : toutes les dates
MAX_DATES_LENT = 50                          # cas HMM coûteux (1 et 11) : voir « Écarts au protocole »
MAX_DATES_DEPOTS = 30                        # dépôts réels lents (LSEG, QuhiQuhihi), 1 graine


# ---------- Données ----------

def marche_simule(graine: int, n: int = N_SIMULE) -> pd.DataFrame:
    """Deux régimes persistants (calme haussier / agité baissier), plus une 2e série et une colonne à trous."""
    rng = np.random.default_rng(1000 + graine)
    etat, r = 0, []
    for _ in range(n):
        if rng.random() < 0.01:
            etat = 1 - etat
        r.append(rng.normal(0.0005, 0.008) if etat == 0 else rng.normal(-0.001, 0.025))
    idx = pd.bdate_range("2000-01-03", periods=n)
    ret = pd.Series(r, index=idx)
    d = pd.DataFrame({"ret": ret, "close": 100 * (1 + ret).cumprod(),
                      "ret2": rng.normal(0.0002, 0.006, n) - 0.3 * ret.values})
    trous = (np.arange(n) % 10) >= 7                         # 3 jours manquants sur 10
    d["x"] = d["close"].where(~trous)
    return d


# ---------- Corpus : cas sur données simulées ----------

def r20(d):
    return d["ret"].rolling(20).mean()


CAS_SIMULES = {
    # n° : (libellé, fuite attendue, calcul)
    5: ("Normalisation sur toute la série", True, lambda d: (r20(d) - r20(d).mean()) / r20(d).std()),
    6: ("Variable décalée shift(-1)", True, lambda d: d["ret"].shift(-1)),
    7: ("bfill sur des trous", True, lambda d: d["x"].bfill()),
    8: ("Moyenne mobile centrée (3 jours de futur)", True, lambda d: d["close"].rolling(7, center=True).mean()),
    9: ("M1 : fuite au dernier jour ouvré de chaque trimestre", True,
        lambda d: r20(d).where((d.index + pd.offsets.BQuarterEnd(0)) != d.index, d["ret"].shift(-1))),
    10: ("M2 : seuil rare sur le futur (5 jours > +25 %)", True,
         lambda d: (d["ret"].rolling(5).sum().shift(-5) > 0.25).astype(float)),
    13: ("Règle 200 jours et ciblage de volatilité (E04)", False,
         lambda d: pd.DataFrame({"r200": regle_200(d["close"]), "vol": poids_vol(d["ret"], 0.15)})),
    14: ("Variables d'E00 (moyennes exponentielles)", False, lambda d: variables(d["ret"])),
    15: ("Normalisation sur fenêtre qui s'agrandit", False,
         lambda d: (r20(d) - r20(d).expanding().mean()) / r20(d).expanding().std()),
}


# ---------- Corpus : cas E00 sur le Nasdaq-100 (signaux seulement) ----------

def cas_ndx() -> tuple[pd.DataFrame, pd.Index, dict]:
    prix = charger_prix()
    ret = prix["ret"]
    Xb = variables(ret)
    Xtr_b = Xb.loc[DEBUT_TRAIN:FIN_TRAIN]
    Xtr = standardiser(Xtr_b, Xtr_b)
    m, h = hmm_ajuste(Xtr, ret)              # ajustés une fois sur l'entraînement (hors calcul)
    jm = jm_ajuste(Xtr, ret)

    def x_test(d):
        return standardiser(variables(d["ret"]).loc[DEBUT_TEST:], Xtr_b)

    def cas_a(d):
        X = standardiser(variables(d["ret"]).loc[DEBUT_TRAIN:], variables(d["ret"]).loc[DEBUT_TRAIN:])
        ma, ha = hmm_ajuste(X, d["ret"])
        return pd.Series(ma.predict(X.values) == ha, index=X.index).loc[DEBUT_TEST:].astype(float)

    def cas_c(d):
        Xc = pd.concat([Xtr, x_test(d)])
        return pd.Series(hmm_filtre(m, Xc)[:, h], index=Xc.index).loc[DEBUT_TEST:]

    cas = {
        1: ("E00 A : HMM ajusté et décodé sur toute la série", True, cas_a),
        2: ("E00 B : Viterbi sur le test", True,
            lambda d: pd.Series(m.predict(x_test(d).values) == h, index=x_test(d).index).astype(float)),
        3: ("E00 B' : lissage avant-arrière", True,
            lambda d: pd.Series(m.predict_proba(x_test(d).values)[:, h], index=x_test(d).index)),
        4: ("JM predict() sur le test", True,
            lambda d: pd.Series(np.asarray(jm.predict(x_test(d))) == 0, index=x_test(d).index).astype(float)),
        11: ("E00 C : filtre avant du HMM", False, cas_c),
        12: ("JM predict_online", False,
             lambda d: pd.Series(np.asarray(jm.predict_online(pd.concat([Xtr, x_test(d)]))) == 0,
                                 index=pd.concat([Xtr, x_test(d)]).index).loc[DEBUT_TEST:].astype(float)),
    }
    dates = prix.loc[DEBUT_TEST:FIN_TEST].index
    return prix.loc[:FIN_TEST], dates, cas


# ---------- Dépôts réels, reproduits sans exécuter leur code ----------

def depot_jackson(d, window=20, threshold=0.05, min_train=252):
    """jackson-video-resources/markov-hedge-fund-method, commit fe24cf9, licence MIT
    (© 2026 Lewis Jackson Ventures Ltd), scripts/markov_regime.py:155-170 (label_regimes) et 209-257
    (walk_forward_backtest). Signal en t : signe(P[état t → haussier] − P[état t → baissier]), avec la
    matrice de transition estimée sur labels[:t]. Adaptation : on renvoie le signal pour chaque t
    (la boucle d'origine s'arrête la veille de la fin, parce qu'elle note le signal avec le rendement de t+1)."""
    close = d["close"]
    rr = close.pct_change(window)
    lab = pd.Series(1, index=close.index)
    lab[rr > threshold], lab[rr < -threshold] = 2, 0
    lab = lab.loc[rr.notna()].to_numpy()
    idx = close.index[rr.notna()]
    counts, sig = np.zeros((3, 3)), {}
    for i in range(min_train - 1):
        counts[lab[i], lab[i + 1]] += 1
    for t in range(min_train, len(lab)):
        P = counts / np.where(counts.sum(1, keepdims=True) == 0, 1, counts.sum(1, keepdims=True))
        sig[idx[t]] = np.sign(P[lab[t], 2] - P[lab[t], 0])
        counts[lab[t - 1], lab[t]] += 1
    return pd.Series(sig)


def depot_akash(d):
    """akash-kumar5/CryptoMarket_Regime_Classifier, commit 769d67c, SANS licence : logique réécrite
    (code non recopié). Source : src/regime_label.py:8-48 et dashboard/pages/3_Regime_Classifier.py:78-86.
    Variables → centrage-réduction sur tout l'échantillon → ACP sur tout l'échantillon → HMM à 3 états
    ajusté sur tout l'échantillon → Viterbi sur tout l'échantillon → état le plus volatil. Nos variables :
    volatilité et rendement moyen sur 20 jours (le dépôt en utilise des dizaines)."""
    f = pd.DataFrame({"vol": d["ret"].rolling(20).std(), "moy": r20(d)}).dropna()
    X = PCA(n_components=2).fit_transform(StandardScaler().fit_transform(f.values))
    m = GaussianHMM(n_components=3, covariance_type="diag", n_iter=200, random_state=42).fit(X)
    etats = m.predict(X)
    plus_volatil = f.groupby(etats)["vol"].mean().idxmax()
    return pd.Series((etats == plus_volatil).astype(float), index=f.index)


def depot_lseg(d, debut=300, pas=20):
    """LSEG-API-Samples/Article.RD.Python.MarketRegimeDetection…, commit 906b467, SANS licence : logique
    réécrite. Source : carnet « Market regime detection.ipynb », cellules 22 (variable : log-rendement de
    la moyenne mobile 7 jours), 45 (feed_forward_training) et 54 (HMM 2 états, réajusté tous les 20 jours).
    À chaque date du test, état = dernier état du Viterbi sur les données jusqu'à cette date. Numéros
    d'états BRUTS (non réalignés), comme dans le carnet."""
    ma = d["close"].rolling(7).mean()
    f = np.log(ma / ma.shift(1)).dropna()
    x = f.to_numpy().reshape(-1, 1)

    def ajuster(n):
        return GaussianHMM(n_components=2, covariance_type="full", random_state=100).fit(x[:n])

    m, etats = ajuster(debut), {}
    for i in range(len(x) - debut):
        n = debut + i + 1
        etats[f.index[n - 1]] = float(m.predict(x[:n])[-1])
        if i % pas == 0:
            m = ajuster(n)
    return pd.Series(etats)


def depot_quhi(d, fenetre=252, debut=300):
    """QuhiQuhihi/regime_model, commit 7dd5aec, sans licence générale (NOTICE) : logique réécrite.
    Source : research/models.py:13-36 (émission, pas avant, filtre) et 110-168 (forecasts). Réajustement
    mensuel d'un HMM à 2 états sur une fenêtre glissante (504 jours dans le dépôt, 252 ici faute de
    données simulées), variables centrées-réduites sur la fenêtre, puis filtre avant jour après jour.
    Signal : probabilité de l'état le plus volatil. Adaptation : on renvoie le signal pour chaque t (la
    boucle d'origine s'arrête la veille de la fin, parce qu'elle associe la cible t+1)."""
    x = d[["ret", "ret2"]].to_numpy()
    idx, sortie, modele = d.index, {}, None
    for t in range(debut, len(idx)):
        if modele is None or idx[t].month != idx[t - 1].month:
            w = x[t - fenetre + 1:t + 1]
            mu, sd = w.mean(0), w.std(0, ddof=1)
            hmm = GaussianHMM(n_components=2, covariance_type="diag", n_iter=200, tol=0.01, random_state=19)
            hmm.fit((w - mu) / sd)
            alpha = hmm.predict_proba((w - mu) / sd)[-1]   # dernier point d'une fenêtre : lissé = filtré
            modele = (hmm, mu, sd, int(np.argmax(hmm._covars_[:, 0])))
        else:
            hmm, mu, sd, _ = modele
            z = (x[t] - mu) / sd
            log_em = hmm._compute_log_likelihood(z[None, :])[0]
            a = np.log(np.maximum(alpha @ hmm.transmat_, 1e-300)) + log_em
            alpha = np.exp(a - a.max())
            alpha /= alpha.sum()
        sortie[idx[t]] = alpha[modele[3]]
    return pd.Series(sortie)


DEPOTS = {
    "akash-kumar5 (étiquettes HMM globales)": (True, depot_akash, None),
    "LSEG (numéros d'états bruts)": (False, depot_lseg, MAX_DATES_DEPOTS),
    "QuhiQuhihi (filtre avant mensuel)": (False, depot_quhi, MAX_DATES_DEPOTS),
    "jackson (matrice de transition sur le passé)": (False, depot_jackson, None),
}


# ---------- Expérience ----------

def lancer(cas_id, libelle, attendu, calcul, donnees, dates, chauffe, graine, max_dates):
    lignes = []
    for version, f in (("durcie", verifier_anticipation), ("minimale", verifier_minimal)):
        kw = {"dates": dates, "chauffe": chauffe, "graine": graine, "arret_premiere_fuite": True}
        if version == "durcie":
            kw["max_dates"] = max_dates
        t0 = time.time()
        r = f(calcul, donnees, **kw)
        lignes.append({"cas": cas_id, "libelle": libelle, "fuite_attendue": attendu, "graine": graine,
                       "version": version, "fuite_vue": r.fuite, "correct": r.fuite == attendu,
                       "premiere_date": r.premiere_date_fautive, "modes": ",".join(sorted(set(r.modes))),
                       "dates_testees": r.dates_testees, "secondes": round(time.time() - t0, 2)})
    return lignes


def main() -> None:
    prix_ndx, dates_ndx, cas_e00 = cas_ndx()
    lignes, debut = [], time.time()
    total = N_GRAINES * (len(CAS_SIMULES) + len(cas_e00))
    k = 0
    for g in range(N_GRAINES):
        sim = marche_simule(g)
        for cid, (lib, att, calc) in CAS_SIMULES.items():
            lignes += lancer(cid, lib, att, calc, sim, None, CHAUFFE_SIMULE, g, 500)
            k += 1
        for cid, (lib, att, calc) in cas_e00.items():
            lignes += lancer(cid, lib, att, calc, prix_ndx, dates_ndx, None, g,
                             MAX_DATES_LENT if cid in (1, 11) else 500)
            k += 1
            eta = (time.time() - debut) / k * (total - k)
            print(f"  graine {g + 1}/{N_GRAINES}, cas {cid} : {k}/{total}, reste ~{eta / 60:.0f} min", flush=True)
    corpus = pd.DataFrame(lignes)
    corpus.to_csv(SORTIE / "e08_corpus.csv", index=False)

    lancer_depots()
    sensibilite_m2()
    decider(corpus)


def lancer_depots() -> None:
    depots, sim = [], marche_simule(0)
    for nom, (att, calc, mx) in DEPOTS.items():
        t0 = time.time()
        r = verifier_anticipation(calc, sim, chauffe=CHAUFFE_SIMULE, max_dates=mx or 500, graine=0)
        depots.append({"depot": nom, "fuite_attendue": att, "fuite_vue": r.fuite, "correct": r.fuite == att,
                       "dates_testees": r.dates_testees, "dates_fautives": len(r.dates_fautives),
                       "premiere_date": r.premiere_date_fautive, "modes": ",".join(sorted(set(r.modes))),
                       "essais_en_erreur": len(r.erreurs),
                       "modes_en_erreur": ",".join(sorted({m for _, m, _ in r.erreurs})),
                       "secondes": round(time.time() - t0, 1)})
        print(f"  dépôt {nom} : {r}", flush=True)
    pd.DataFrame(depots).to_csv(SORTIE / "e08_depots.csv", index=False)


def sensibilite_m2() -> None:
    """Cas 10 avec le seuil du protocole (+15 %), le code ayant tourné avec +25 % (écart non voulu)."""
    calc = lambda d: (d["ret"].rolling(5).sum().shift(-5) > 0.15).astype(float)   # noqa: E731
    lignes = []
    for g in range(N_GRAINES):
        lignes += lancer(10, "M2 au seuil du protocole (+15 %)", True, calc, marche_simule(g), None,
                         CHAUFFE_SIMULE, g, 500)
    pd.DataFrame(lignes).to_csv(SORTIE / "e08_m2_seuil_15.csv", index=False)
    print(pd.DataFrame(lignes).groupby("version").fuite_vue.agg(["sum", "count"]).to_string())


def decider(corpus: pd.DataFrame) -> None:
    dur = corpus[corpus.version == "durcie"]
    mini = corpus[corpus.version == "minimale"]
    fn = int((dur.fuite_attendue & ~dur.fuite_vue).sum())
    fp = int((~dur.fuite_attendue & dur.fuite_vue).sum())
    n_fuite, n_propre = int(dur.fuite_attendue.sum()), int((~dur.fuite_attendue).sum())
    manques_mini = mini[mini.fuite_attendue & ~mini.fuite_vue].groupby("cas").size()
    mini_rate_m1_m2 = bool(manques_mini.reindex([9, 10]).fillna(0).sum() > 0)
    print(pd.pivot_table(corpus, index=["cas", "libelle"], columns="version", values="fuite_vue",
                         aggfunc="mean").round(2).to_string())
    print(f"\nVersion durcie : {fn} fuite(s) manquée(s) sur {n_fuite}, {fp} fausse(s) alerte(s) sur {n_propre}")
    print(f"Version minimale : fuites manquées par cas : {manques_mini.to_dict()}")
    if fn > 0:
        v = "H46 RÉFUTÉE (la version durcie rate au moins une fuite)"
    elif fp == 0 and mini_rate_m1_m2:
        v = "H46 NON RÉFUTÉE"
    elif fp == 0:
        v = "NON CONCLUANT (la version minimale ne rate rien non plus)"
    else:   # le protocole ne réfute H46 que sur une fuite manquée
        v = "NON CONCLUANT (aucune fuite manquée, mais des fausses alertes)"
    print(f"Verdict : {v}")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["depots"]:   # reprise après le corpus (le plantage du 18/12/2026)
        lancer_depots()
        sensibilite_m2()
        decider(pd.read_csv(SORTIE / "e08_corpus.csv"))
    else:
        main()
