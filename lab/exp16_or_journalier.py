"""
ORION THUNDER — EXP16 : l'or en JOURNALIER avec la méthode du propriétaire (Heikin Ashi + MA + MACD + Bollinger).

Critères fixés AVANT les tests : docs/thunder/EXP16_CRITERES_OR_JOURNALIER.md (13/12/2026).
Données : Yahoo Finance GC=F (or COMEX continu), journalier, 2000 → 11/2026. Étude 2000-2015, contrôle 2016 → 11/2026.
Coûts CFD or (type eToro) : 0,03 % l'aller-retour + 0,02 % par nuit calendaire détenue (prudent = doublé).

Lancer : python lab/exp16_or_journalier.py
"""
from __future__ import annotations

import itertools
import json
import os
import sys
import time
import urllib.request

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from exp15_levier_proprio import GRIDS, leverage_run, rand_means, simulate  # noqa: E402

STUDY = ("2000-01-01", "2015-12-31")
CONTROL = ("2016-01-01", "2026-11-30")
SIDE = 0.00015      # 0,03 % l'aller-retour
NIGHT = 0.0002      # 0,02 % par nuit calendaire
LEVERS = [1, 2, 5, 10]


def load_gold():
    cache = os.path.join(HERE, "data", "yahoo", "GC=F_1d.csv")
    if not os.path.exists(cache) or time.time() - os.path.getmtime(cache) > 7 * 86400:
        url = ("https://query1.finance.yahoo.com/v8/finance/chart/GC%3DF?period1=946684800"
               f"&period2={int(time.time())}&interval=1d")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            res = json.loads(r.read())["chart"]["result"][0]
        q = res["indicators"]["quote"][0]
        df = pd.DataFrame({k: q[k] for k in ("open", "high", "low", "close", "volume")},
                          index=pd.to_datetime(res["timestamp"], unit="s", utc=True).normalize())
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        df.to_csv(cache)
    df = pd.read_csv(cache, index_col=0, parse_dates=True)
    df = df.dropna(subset=["open", "high", "low", "close"])
    df = df[(df.open > 0) & (df.close > 0)]
    df = df[~df.index.duplicated()].sort_index()
    return df[:CONTROL[1]]


def night_cost(df, fee):
    nights = pd.Series(df.index, index=df.index).shift(-1).sub(pd.Series(df.index, index=df.index)).dt.days
    return nights.fillna(1).clip(lower=0) * fee


def period_stats(net, tr, a, b):
    n = net[a:b]; t = tr[(tr.time >= a) & (tr.time <= b + " 23:59")]
    eq = (1 + n).cumprod()
    yrs = max((n.index[-1] - n.index[0]).days / 365.25, 1e-9)
    tot = eq.iloc[-1] - 1
    dd = (eq / eq.cummax() - 1).min()
    w, l_ = t.net[t.net > 0].sum(), -t.net[t.net <= 0].sum()
    return {"total_%": tot * 100, "cagr_%": ((1 + tot) ** (1 / yrs) - 1) * 100 if tot > -1 else -100,
            "dd_%": dd * 100, "pf": w / l_ if l_ > 0 else np.inf, "trades": len(t),
            "brut_moy_%": t.gross.mean() * 100 if len(t) else np.nan,
            "annees_pos": int(sum(((1 + n[str(y)]).prod() - 1) > 0 for y in range(int(a[:4]), int(b[:4]) + 1) if len(n[str(y)])))}


def buy_hold(df, a, b):
    x = df[a:b]
    eq = x.close / x.open.iloc[0]
    # acheter-garder en CFD = frais de nuit tous les jours : on montre les deux (sans et avec frais de nuit)
    days = (x.index[-1] - x.index[0]).days; yrs = days / 365.25
    tot = eq.iloc[-1] - 1
    tot_cfd = eq.iloc[-1] * (1 - NIGHT) ** days * (1 - 2 * SIDE) - 1
    dd = (eq / eq.cummax() - 1).min()
    return {"total_%": tot * 100, "cagr_%": ((1 + tot) ** (1 / yrs) - 1) * 100, "dd_%": dd * 100,
            "total_cfd_%": tot_cfd * 100, "cagr_cfd_%": ((1 + tot_cfd) ** (1 / yrs) - 1) * 100}


def main():
    df = load_gold()
    print(f"or journalier : {len(df)} jours, {df.index[0].date()} → {df.index[-1].date()}")
    hold_b, hold_p = night_cost(df, NIGHT), night_cost(df, 2 * NIGHT)
    rows, per_fam = [], {}
    for fam, (fn, grid) in GRIDS.items():
        for mode in ("long", "longshort"):
            res = []
            for vals in itertools.product(*grid.values()):
                params = dict(zip(grid.keys(), vals))
                sig = fn(df, {}, mode, **params)
                net, tr, p = simulate(df, sig, hold_b, SIDE, True, None)
                netp, trp, _ = simulate(df, sig, hold_p, 2 * SIDE, True, None)
                st = period_stats(net, tr, *STUDY); ct = period_stats(net, tr, *CONTROL)
                pr = period_stats(netp, trp, *CONTROL)
                res.append((params, st, ct, pr, net, tr, p))
                rows.append({"famille": fam, "mode": mode, "params": str(params),
                             **{f"etude_{k}": v for k, v in st.items()}, **{f"ctrl_{k}": v for k, v in ct.items()},
                             "prudent_ctrl_total_%": pr["total_%"]})
            per_fam[(fam, mode)] = res
    pd.DataFrame(rows).to_csv(os.path.join(HERE, "results", "EXP16_toutes_variantes.csv"), index=False)

    bh_s, bh_c = buy_hold(df, *STUDY), buy_hold(df, *CONTROL)
    calmar_bh = bh_c["cagr_%"] / abs(bh_c["dd_%"])
    print(f"acheter-garder : étude {bh_s['total_%']:.0f} % (perte max {bh_s['dd_%']:.0f} %), "
          f"contrôle {bh_c['total_%']:.0f} % (perte max {bh_c['dd_%']:.0f} %) ; en CFD avec frais de nuit : "
          f"étude {bh_s['total_cfd_%']:.0f} %, contrôle {bh_c['total_cfd_%']:.0f} %")
    sel = []
    for (fam, mode), res in per_fam.items():
        plateau = np.mean([(r[1]["total_%"] > 0) and (r[2]["total_%"] > 0) for r in res])
        params, st, ct, pr, net, tr, p = max(res, key=lambda r: r[1]["total_%"])
        trc = tr[tr.time >= CONTROL[0]]
        thr = np.nan
        if len(trc) >= 20:
            sums, n = rand_means(df[CONTROL[0]:CONTROL[1]], trc, mode, SIDE)
            thr = np.percentile(sums / n, 99) * 100
        real = trc.net.mean() * 100 if len(trc) else np.nan
        calmar = ct["cagr_%"] / abs(ct["dd_%"]) if ct["dd_%"] < 0 else np.inf
        crit = {"C1": ct["total_%"] > 0 and ct["pf"] >= 1.2, "C2": pr["total_%"] > 0, "C3": ct["trades"] >= 50,
                "C4": (ct["brut_moy_%"] or 0) >= 2 * 2 * SIDE * 100, "C5": plateau >= 0.6, "C6": ct["annees_pos"] >= 7,
                "C7": ct["dd_%"] >= -25, "C8": bool(np.isfinite(thr) and real > thr), "C9": calmar > calmar_bh}
        sel.append({"famille": fam, "mode": mode, "params": str(params), "etude_%": st["total_%"], "etude_dd_%": st["dd_%"],
                    "ctrl_%": ct["total_%"], "ctrl_cagr_%": ct["cagr_%"], "ctrl_dd_%": ct["dd_%"], "pf": ct["pf"],
                    "trades": ct["trades"], "brut_moy_%": ct["brut_moy_%"], "annees_pos/11": ct["annees_pos"],
                    "prudent_%": pr["total_%"], "plateau_%": plateau * 100, "hasard99_%": thr, "net_moy_%": real,
                    "calmar": calmar, "calmar_BH": calmar_bh, **crit, "TOUS": all(crit.values())})
    s = pd.DataFrame(sel)
    s.to_csv(os.path.join(HERE, "results", "EXP16_selection.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(s.round(2).to_string(index=False))
    print("\nPassent les 9 critères :", int(s.TOUS.sum()))

    # levier : méthode du propriétaire (meilleur réglage d'étude) + tout ce qui passe
    lev = []
    for (fam, mode), res in per_fam.items():
        row = s[(s.famille == fam) & (s["mode"] == mode)].iloc[0]
        if fam != "PROPRIO_4_indicateurs" and not row.TOUS:
            continue
        params, st, ct, pr, net, tr, p = max(res, key=lambda r: r[1]["total_%"])
        for a, b, lab in ((*STUDY, "etude"), (*CONTROL, "controle")):
            x = df[a:b]; i0 = df.index.get_indexer([x.index[0]])[0]
            for L in LEVERS:
                eq, nc = leverage_run(x, p[i0:i0 + len(x)], net.to_numpy()[i0:i0 + len(x)], L)
                lev.append({"famille": fam, "mode": mode, "params": str(params), "periode": lab, "levier": L,
                            "100€_fin": eq.iloc[-1], "perte_max_%": (eq / eq.cummax() - 1).min() * 100, "coupures": nc,
                            "minimum_€": eq.min()})
    lv = pd.DataFrame(lev)
    lv.to_csv(os.path.join(HERE, "results", "EXP16_levier.csv"), index=False)
    print(lv.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
