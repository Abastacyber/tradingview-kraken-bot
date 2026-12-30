"""
EXPÉRIENCE 18 — L'or en détention longue pour le GARDIEN (laboratoire uniquement, aucun changement du bot réel).

Critère fixé AVANT : docs/thunder/EXP18_CRITERES_OR_GARDIEN.md (13/12/2026).
A gardien BTC seul · B 50 % gardien + 50 % or gardé · C idem rééquilibré chaque année · D gardien avec « parking » en or
quand il est en euros · E règle du gardien appliquée à l'or (information).
Or en euros = Yahoo GC=F ÷ EUR/USD. Conversions 0,40 % (limit Kraken), garde 0,12 %/an sur l'or.

Lancer : python lab/exp18_or_gardien.py
"""
from __future__ import annotations

import itertools
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data  # noqa: E402
import exp09_indicateurs_aegis as X  # noqa: E402
from exp08_taille_volatilite import calmar, md  # noqa: E402
from exp16_or_journalier import load_gold  # noqa: E402
from exp17_forex import load_fx  # noqa: E402

IS, OOS = ("2020-01-01", "2023-12-31"), ("2024-01-01", "2026-11-30")
GRID = list(itertools.product((10, 15, 20, 30), (40, 50, 75, 100)))
FEE = 0.004
CUSTODY = 0.0012


def gold_eur():
    g = load_gold(); fx = load_fx("EURUSD", "1d")
    fx = fx.close.reindex(g.index).ffill()
    out = g[["open", "high", "low", "close"]].div(fx, axis=0).dropna()
    out["volume"] = 1.0
    return out


def gold_on(index, ge):
    return ge.close.reindex(ge.index.union(index)).ffill().reindex(index)


def sim_parking(d, gp, fast, slow):
    """Gardien BTC (même logique que X.simulate) dont les euros sont placés en or."""
    f, s, t = X.S.ema(d.close, fast), X.S.ema(d.close, slow), X.S.ema(d.close, 200)
    ok = ((f > s) & (d.close > t)).to_numpy(); out = (f < s).to_numpy()
    o, h, l, c = (d[k].to_numpy() for k in ("open", "high", "low", "close"))
    a = X.atr(d).to_numpy(); g = gp.to_numpy()
    eq = np.empty(len(d)); day = 1 - CUSTODY / 365
    gold = (1 - FEE) / g[0]; qty = 0.0; ext = stop = 0.0; in_pos = False; pending = 0; n_conv = 1
    for i in range(len(d)):
        if pending == 1 and not in_pos:
            eur = gold * g[i] * (1 - FEE); gold = 0.0
            qty = eur * (1 - FEE) / o[i]; in_pos, ext, stop = True, h[i], o[i] - X.STOP_K * a[i - 1]; n_conv += 2
        elif pending == 2 and in_pos:
            eur = qty * o[i] * (1 - FEE); qty = 0.0; in_pos = False
            gold = eur * (1 - FEE) / g[i]; n_conv += 2
        pending = 0
        if in_pos and l[i] <= stop:
            eur = qty * min(o[i], stop) * (1 - X.STOP_SLIP) * (1 - X.STOP_FEE); qty = 0.0; in_pos = False
            gold = eur * (1 - FEE) / g[i]; n_conv += 2
        if in_pos:
            ext = max(ext, h[i]); stop = max(stop, ext - X.STOP_K * a[i])
            if out[i]:
                pending = 2
        else:
            gold *= day
            if i >= 200 and ok[i]:
                pending = 1
        eq[i] = qty * c[i] * (1 - FEE) if in_pos else gold * g[i] * (1 - FEE)
    return pd.Series(eq, index=d.index), n_conv


def gold_bh(gp):
    days = np.arange(len(gp))
    return pd.Series((1 - FEE) * gp.to_numpy() / gp.iloc[0] * (1 - CUSTODY / 365) ** days * (1 - FEE), index=gp.index)


def mix(eqA, eqG, rebalance):
    a = (eqA / eqA.iloc[0]).to_numpy(); g = (eqG / eqG.iloc[0]).to_numpy(); idx = eqA.index
    va, vg = 0.5, 0.5; out = np.empty(len(a)); la, lg = a[0], g[0]
    for i in range(len(a)):
        va *= a[i] / la; vg *= g[i] / lg; la, lg = a[i], g[i]
        if rebalance and i > 0 and idx[i].year != idx[i - 1].year:
            tot = va + vg; move = abs(va - tot / 2); tot -= move * FEE
            va = vg = tot / 2
        out[i] = va + vg
    return pd.Series(out, index=idx)


def q1_gold_long(ge):
    c = ge.close["2004-01-01":]
    yrs = (c.index[-1] - c.index[0]).days / 365.25
    cagr = (c.iloc[-1] / c.iloc[0]) ** (1 / yrs) - 1
    dd = c / c.cummax() - 1
    under = (dd < 0).astype(int); longest = run = 0
    for v in under:
        run = run + 1 if v else 0; longest = max(longest, run)
    r3 = c.pct_change(756).dropna()
    yearly = c.resample("YE").last().pct_change().dropna()
    return {"periode": f"{c.index[0].date()} → {c.index[-1].date()}", "multiplie_par": c.iloc[-1] / c.iloc[0],
            "rendement_annuel_%": cagr * 100, "perte_max_%": dd.min() * 100, "pire_baisse_duree_jours_cotes": longest,
            "fenetres_3ans_gagnantes_%": (r3 > 0).mean() * 100, "annees_negatives": int((yearly < 0).sum()),
            "annees": len(yearly), "pire_annee_%": yearly.min() * 100}


def main():
    ge = gold_eur()
    q1 = q1_gold_long(ge)
    print("Q1 or en euros :", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in q1.items()})
    d = data.load("1d", start=(2020, 1), sym="BTCEUR")
    gp = gold_on(d.index, ge)
    gbh = gold_bh(gp)
    rows, wins = [], {k: [] for k in "BCD"}
    for fast, slow in GRID:
        eqA, _ = X.simulate(d, fast, slow)
        eqD, nconv = sim_parking(d, gp, fast, slow)
        eqs = {"A": eqA, "B": mix(eqA, gbh, False), "C": mix(eqA, gbh, True), "D": eqD}
        res = {}
        for per, (a, b) in (("etude", IS), ("controle", OOS)):
            for k, e in eqs.items():
                res[(k, per)] = calmar(e.loc[a:b])
        for k in "BCD":
            ok = (res[(k, "etude")][2] > res[("A", "etude")][2] and res[(k, "controle")][2] > res[("A", "controle")][2]
                  and res[(k, "controle")][1] >= res[("A", "controle")][1])
            wins[k].append(ok)
        rows.append({"rapide": fast, "lente": slow, **{f"{k}_{per}_cagr": round(v[0], 1) for (k, per), v in res.items()},
                     **{f"{k}_{per}_dd": round(v[1], 1) for (k, per), v in res.items()},
                     **{f"{k}_{per}_calmar": round(v[2], 2) for (k, per), v in res.items()}, "D_conversions": nconv})
    r = pd.DataFrame(rows)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    r.to_csv(os.path.join(HERE, "results", "EXP18_reglages.csv"), index=False)
    verdict = {k: np.mean(v) * 100 for k, v in wins.items()}
    print("Part des 16 réglages où la variante bat A (étude ET contrôle, perte max pas pire) :", {k: round(v) for k, v in verdict.items()})
    ref = r[(r.rapide == 20) & (r.lente == 50)].iloc[0]
    table = []
    for k, name in (("A", "A. Gardien BTC seul"), ("B", "B. 50 % gardien + 50 % or gardé"),
                    ("C", "C. idem, rééquilibré chaque année"), ("D", "D. gardien + parking en or")):
        table.append([name, f"{ref[f'{k}_etude_cagr']} %/an", f"{ref[f'{k}_etude_dd']} %", ref[f"{k}_etude_calmar"],
                      f"{ref[f'{k}_controle_cagr']} %/an", f"{ref[f'{k}_controle_dd']} %", ref[f"{k}_controle_calmar"],
                      "—" if k == "A" else f"{verdict[k]:.0f} %"])
    t = pd.DataFrame(table, columns=["Portefeuille", "Étude rendement", "Étude perte max", "Étude Calmar",
                                     "Contrôle rendement", "Contrôle perte max", "Contrôle Calmar", "Réglages > A"])
    print(md(t))
    # or seul en acheter-garder et avec la règle du gardien (information)
    for per, (a, b) in (("etude", IS), ("controle", OOS)):
        bh = calmar(gbh.loc[a:b]); print(f"or acheter-garder {per}: {bh[0]:.1f} %/an, perte max {bh[1]:.1f} %, Calmar {bh[2]:.2f}")
    ge2 = ge["2003-01-01":]
    eg = [calmar(X.simulate(ge2, f_, s_)[0].loc[a:b])[2] for f_, s_ in GRID for (a, b) in (("2004-01-01", "2015-12-31"),)]
    egc = [calmar(X.simulate(ge2, f_, s_)[0].loc[a:b])[2] for f_, s_ in GRID for (a, b) in (("2016-01-01", "2026-11-30"),)]
    bh1, bh2 = calmar(ge2.close.loc["2004":"2015"]), calmar(ge2.close.loc["2016":"2026-11-30"])
    print(f"E. règle du gardien sur l'or (Calmar médian, 16 réglages) : 2004-2015 {np.median(eg):.2f} (acheter-garder {bh1[2]:.2f}) ; "
          f"2016-2026 {np.median(egc):.2f} (acheter-garder {bh2[2]:.2f}) ; réglages meilleurs que garder : "
          f"{np.mean([x > bh1[2] for x in eg]) * 100:.0f} % / {np.mean([x > bh2[2] for x in egc]) * 100:.0f} %")
    corr = d.close.pct_change().corr(gp.pct_change())
    print(f"corrélation journalière BTC / or (2020-2026) : {corr:.2f}")


if __name__ == "__main__":
    main()
