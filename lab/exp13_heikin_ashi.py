"""
EXPÉRIENCE 13 — Heikin Ashi comme système de tendance ou comme signal de SORTIE (bougies journalières).

EXP09 : Heikin Ashi comme confirmation du jour d'ACHAT du gardien → neutre. Le propriétaire l'utilisait pour suivre
les tendances (or, eToro, début du bot) : on teste ici ses deux autres rôles classiques.

Règles fixées AVANT (réglages réels : stop 12 ATR, limit 0,40 %, stop = immédiat 0,80 % + 0,5 %) :
  H1 SYSTÈME HEIKIN ASHI : achat après N bougies HA vertes d'affilée ET prix > EMA de tendance ;
     vente après N bougies HA rouges d'affilée. N ∈ {1, 2, 3}, EMA de tendance ∈ {150, 200, 250} (9 réglages voisins).
  H2 GARDIEN + SORTIE HEIKIN ASHI : gardien inchangé à l'achat ; sortie si EMA rapide < lente OU N bougies HA rouges
     d'affilée (N ∈ {2, 3}), sur les 16 réglages du gardien.
Critère : H1 adoptable si ≥ 75 % de réglages gagnants ET Calmar médian ≥ celui du gardien, étude ET contrôle, BTC ET ETH.
H2 adoptable si meilleur Calmar que le gardien (même réglage) pour la majorité des réglages, étude ET contrôle, BTC ET ETH.
"""
from __future__ import annotations

import itertools
import os
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import data  # noqa: E402
import strategies as S  # noqa: E402
from exp08_taille_volatilite import atr, calmar, md  # noqa: E402
from exp09_indicateurs_aegis import heikin_ashi  # noqa: E402

IS, OOS = ("2020-01-01", "2023-12-31"), ("2024-01-01", "2100-01-01")
GARDIEN_GRID = list(itertools.product((10, 15, 20, 30), (40, 50, 75, 100)))
FEE, STOP_FEE, STOP_SLIP, K = 0.004, 0.008, 0.005, 12.0


def streak(mask: pd.Series, n: int) -> pd.Series:
    """Vrai si les n dernières bougies vérifient la condition."""
    return mask.astype(int).rolling(n).sum() == n


def simulate(d, ok, out):
    ok, out = ok.fillna(False).to_numpy(), out.fillna(False).to_numpy()
    o, h, l, c = (d[k].to_numpy() for k in ("open", "high", "low", "close"))
    a = atr(d).to_numpy()
    eq = np.empty(len(d))
    cash, qty, ext, stop, inp, pend = 1.0, 0.0, 0.0, 0.0, False, 0
    n_buys = []
    for i in range(len(d)):
        if pend == 1 and not inp:
            qty = cash * (1 - FEE) / o[i]; inp, ext, stop = True, h[i], o[i] - K * a[i - 1]; n_buys.append(d.index[i])
        elif pend == 2 and inp:
            cash = qty * o[i] * (1 - FEE); inp = False
        pend = 0
        if inp and l[i] <= stop:
            cash = qty * min(o[i], stop) * (1 - STOP_SLIP) * (1 - STOP_FEE); inp = False
        if inp:
            ext = max(ext, h[i]); stop = max(stop, ext - K * a[i])
            if out[i]:
                pend = 2
        elif i >= 250 and ok[i]:
            pend = 1
        eq[i] = qty * c[i] * (1 - FEE) if inp else cash
    return pd.Series(eq, index=d.index), n_buys


def evaluate(d, ok, out, a, b):
    eq, buys = simulate(d, ok, out)
    e = eq.loc[a:b]
    years = (e.index[-1] - e.index[0]).days / 365.25
    return calmar(e) + ((e.iloc[-1] / e.iloc[0] - 1) * 100, len([x for x in buys if a <= str(x.date()) <= b]) / years)


def main():
    rows = []
    for asset in ("BTC", "ETH"):
        d = data.load("1d", start=(2020, 1), sym=f"{asset}EUR")
        ha_o, ha_c, _ = heikin_ashi(d)
        green, red = ha_c > ha_o, ha_c < ha_o
        for pname, (a, b) in (("étude 2020-2023", IS), ("contrôle 2024-2026", OOS)):
            base = {}
            for f, s in GARDIEN_GRID:
                fe, se = S.ema(d.close, f), S.ema(d.close, s)
                base[(f, s)] = evaluate(d, (fe > se) & (d.close > S.ema(d.close, 200)), fe < se, a, b)
            B = np.array(list(base.values()), dtype=float)

            def row(name, V, better=None):
                V = np.array(V, dtype=float)
                return {"marché": asset, "période": pname, "règle": name,
                        "% réglages gagnants": int(round(100 * np.mean(V[:, 3] > 0))),
                        "rendement annuel médian %": round(float(np.median(V[:, 0])), 1),
                        "perte max médiane %": round(float(np.median(V[:, 1])), 1),
                        "Calmar médian": round(float(np.median(V[:, 2])), 2),
                        "achats / an": round(float(np.median(V[:, 4])), 1),
                        "% réglages > gardien (même réglage)": "—" if better is None else int(round(100 * np.mean(better)))}

            rows.append(row("GARDIEN actuel (16 réglages)", B))
            h1 = [evaluate(d, streak(green, n) & (d.close > S.ema(d.close, t)), streak(red, n), a, b)
                  for n, t in itertools.product((1, 2, 3), (150, 200, 250))]
            rows.append(row("H1 système Heikin Ashi (9 réglages)", h1))
            for n in (2, 3):
                vals, better = [], []
                for f, s in GARDIEN_GRID:
                    fe, se = S.ema(d.close, f), S.ema(d.close, s)
                    v = evaluate(d, (fe > se) & (d.close > S.ema(d.close, 200)), (fe < se) | streak(red, n), a, b)
                    vals.append(v); better.append(v[2] > base[(f, s)][2])
                rows.append(row(f"H2 gardien + sortie après {n} bougies HA rouges", vals, better))
            # Vérification complémentaire AJOUTÉE APRÈS COUP (pour ne pas désavantager Heikin Ashi) :
            # H3 = H2 mais, après une sortie, rachat seulement si la bougie HA du jour est verte.
            for n in (2, 3):
                vals, better = [], []
                for f, s in GARDIEN_GRID:
                    fe, se = S.ema(d.close, f), S.ema(d.close, s)
                    v = evaluate(d, (fe > se) & (d.close > S.ema(d.close, 200)) & green, (fe < se) | streak(red, n), a, b)
                    vals.append(v); better.append(v[2] > base[(f, s)][2])
                rows.append(row(f"H3 (ajout après coup) sortie {n} HA rouges + rachat sur HA verte", vals, better))
    res_dir = os.path.join(HERE, "results"); os.makedirs(res_dir, exist_ok=True)
    out = [f"# EXPÉRIENCE 13 — Heikin Ashi : système de tendance et signal de sortie ({date.today().isoformat()})", "",
           "Bougies Heikin Ashi journalières ; réglages réels (stop 12 ATR, limit 0,40 %). Médianes des réglages voisins.", "",
           md(pd.DataFrame(rows)), ""]
    path = os.path.join(res_dir, "EXP13_heikin_ashi.md")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print(path)


if __name__ == "__main__":
    main()
