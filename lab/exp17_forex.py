"""
ORION THUNDER — EXP17 : le forex (EUR/USD, GBP/USD, USD/JPY, AUD/USD) avec la méthode du propriétaire.

Critères fixés AVANT les tests : docs/thunder/EXP17_CRITERES_FOREX.md (13/12/2026).
A. Journalier 2004-2026 (étude 2004-2015, contrôle 2016-11/2026) — test principal.
B. Bougies 1 h 02/2024-11/2026 (étude 03/2024-06/2025, contrôle 07/2025-11/2026) — indicatif.
Coûts CFD (type eToro, estimations) : demi-écart + 0,005 % de glissement par ordre ; 0,01 % par nuit (achat comme vente).

Lancer : python lab/exp17_forex.py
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

PAIRS = {"EURUSD": 0.00010, "GBPUSD": 0.000125, "USDJPY": 0.000085, "AUDUSD": 0.000165}   # coût par ordre
NIGHT = 0.0001
SETS = {
    "1d": {"study": ("2004-01-01", "2015-12-31"), "control": ("2016-01-01", "2026-11-30"),
           "years": list(range(2016, 2027)), "min_years": 7, "levers": [1, 2, 5, 10, 20]},
    "1h": {"study": ("2024-03-01", "2025-06-30"), "control": ("2025-07-01", "2026-11-30"),
           "years": None, "min_years": 2, "levers": [1, 2, 5, 10, 20]},
}


def load_fx(pair, tf):
    cache = os.path.join(HERE, "data", "yahoo", f"{pair}_{tf}.csv")
    if not os.path.exists(cache) or time.time() - os.path.getmtime(cache) > 7 * 86400:
        q = (f"period1=946684800&period2={int(time.time())}&interval=1d" if tf == "1d" else "range=730d&interval=60m")
        req = urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{pair}%3DX?{q}",
                                     headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            res = json.loads(r.read())["chart"]["result"][0]
        qq = res["indicators"]["quote"][0]
        idx = pd.to_datetime(res["timestamp"], unit="s", utc=True)
        if tf == "1d":
            idx = idx.normalize()
        df = pd.DataFrame({k: qq[k] for k in ("open", "high", "low", "close")}, index=idx)
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        df.to_csv(cache)
        time.sleep(1)
    df = pd.read_csv(cache, index_col=0, parse_dates=True).dropna()
    df = df[(df.open > 0) & (df.close > 0)]
    df = df[~df.index.duplicated()].sort_index()
    df["volume"] = 1.0
    return df[:"2026-11-30"]


def night_cost(df, tf, fee):
    if tf == "1d":
        s = pd.Series(df.index, index=df.index)
        return (s.shift(-1) - s).dt.days.fillna(1).clip(lower=0) * fee
    start = df.index; end = start + pd.Timedelta(hours=1)
    t21 = start.normalize() + pd.Timedelta(hours=21)
    return pd.Series(((start <= t21) & (end > t21)).astype(float) * fee, index=df.index)


def close_mask_1h(df):
    key = pd.Series((df.index - pd.Timedelta(hours=20)).floor("1D"), index=df.index)
    return (key.shift(-1) != key).to_numpy()


def tot(net, a, b):
    x = net[a:b]
    return (1 + x).prod() - 1 if len(x) else np.nan


def run_set(tf):
    cfg = SETS[tf]; S, C = cfg["study"], cfg["control"]
    data = {p: load_fx(p, tf) for p in PAIRS}
    print(f"{tf} : " + ", ".join(f"{p} {len(d)} ({d.index[0].date()}→{d.index[-1].date()})" for p, d in data.items()), flush=True)
    durations = ["signal"] if tf == "1d" else ["soir", "signal"]
    rows, store = [], {}
    for fam, (fn, grid) in GRIDS.items():
        for mode, dur in itertools.product(("long", "longshort"), durations):
            for vals in itertools.product(*grid.values()):
                params = dict(zip(grid.keys(), vals))
                for pair, side in PAIRS.items():
                    df = data[pair]
                    sig = fn(df, {}, mode, **params)
                    cm = close_mask_1h(df) if dur == "soir" else None
                    net, tr, p = simulate(df, sig, night_cost(df, tf, NIGHT), side, True, cm)
                    netp, _, _ = simulate(df, sig, night_cost(df, tf, 2 * NIGHT), 2 * side, True, cm)
                    trc = tr[tr.time >= C[0]]
                    yrs = ({y: tot(net, f"{y}-01-01", f"{y}-12-31") for y in cfg["years"]} if cfg["years"] else
                           {"h1": tot(net, C[0], "2026-02-28"), "h2": tot(net, "2026-03-01", C[1])})
                    rows.append({"tf": tf, "famille": fam, "mode": mode, "duree": dur, "params": str(params), "paire": pair,
                                 "etude": tot(net, *S), "ctrl": tot(net, *C), "prudent": tot(netp, *C),
                                 "trades": len(trc), "gross": trc.gross.sum(), "win": trc.net[trc.net > 0].sum(),
                                 "loss": -trc.net[trc.net <= 0].sum(), "side": side,
                                 "annees_pos": sum(v > 0 for v in yrs.values() if np.isfinite(v))})
                    store[(fam, mode, dur, str(params), pair)] = (net, tr, p)
    res = pd.DataFrame(rows)
    res.to_csv(os.path.join(HERE, "results", f"EXP17_{tf}_toutes_variantes.csv"), index=False)

    sel = []
    for (fam, mode, dur), g in res.groupby(["famille", "mode", "duree"]):
        pp = g.groupby("params").agg(etude=("etude", "mean"), ctrl=("ctrl", "mean"), prudent=("prudent", "mean"),
                                     trades=("trades", "sum"), gross=("gross", "sum"), win=("win", "sum"),
                                     loss=("loss", "sum"), side=("side", "mean"),
                                     pos=("ctrl", lambda x: int((x > 0).sum())),
                                     ans=("annees_pos", "mean"))
        plateau = ((pp.etude > 0) & (pp.ctrl > 0)).mean()
        bp = pp.etude.idxmax(); b = pp.loc[bp]
        nets = [store[(fam, mode, dur, bp, pr)][0][C[0]:C[1]] for pr in PAIRS]
        port = pd.concat(nets, axis=1).fillna(0.0).mean(axis=1)
        eq = (1 + port).cumprod(); dd = (eq / eq.cummax() - 1).min()
        yrs_port = ([((1 + port[str(y)]).prod() - 1) for y in cfg["years"]] if cfg["years"] else
                    [((1 + port[C[0]:"2026-02-28"]).prod() - 1), ((1 + port["2026-03-01":C[1]]).prod() - 1)])
        rsum, n_tot, real = 0, 0, 0.0
        for pr in PAIRS:
            df = data[pr]; _, tr, _ = store[(fam, mode, dur, bp, pr)]
            trc = tr[tr.time >= C[0]]
            if len(trc) >= 10:
                sums, n = rand_means(df[C[0]:C[1]], trc, mode, PAIRS[pr])
                rsum = rsum + sums; n_tot += n; real += trc.net.sum()
        thr = np.percentile(rsum / n_tot, 95) * 100 if n_tot else np.nan
        realm = real / n_tot * 100 if n_tot else np.nan
        gm = b.gross / b.trades if b.trades else np.nan
        pf = b.win / b.loss if b.loss > 0 else np.inf
        crit = {"C1": b.ctrl > 0 and pf >= 1.2, "C2": b.prudent > 0, "C3": b.trades >= 100,
                "C4": bool(gm >= 2 * 2 * b.side) if np.isfinite(gm) else False, "C5": plateau >= 0.6,
                "C6": sum(v > 0 for v in yrs_port) >= cfg["min_years"], "C7": dd >= -0.25,
                "C8": bool(np.isfinite(thr) and realm > thr), "C10": b.pos >= 3}
        sel.append({"tf": tf, "famille": fam, "mode": mode, "duree": dur, "params": bp,
                    "etude_moy_%": b.etude * 100, "ctrl_moy_%": b.ctrl * 100, "prudent_%": b.prudent * 100,
                    "pf": pf, "trades": int(b.trades), "brut_moy_%": gm * 100, "cout_AR_%": 2 * b.side * 100,
                    "paires_pos/4": int(b.pos), "plateau_%": plateau * 100, "dd_port_%": dd * 100,
                    "annees_pos": sum(v > 0 for v in yrs_port), "hasard95_%": thr, "net_moy_%": realm,
                    **crit, "TOUS": all(crit.values())})
    s = pd.DataFrame(sel)
    s.to_csv(os.path.join(HERE, "results", f"EXP17_{tf}_selection.csv"), index=False)
    pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40)
    print(s.sort_values("ctrl_moy_%", ascending=False).round(2).to_string(index=False))
    print(f"\n{tf} — passent tous les critères : {int(s.TOUS.sum())}", flush=True)

    lev = []
    for _, r in s.iterrows():
        if r.famille != "PROPRIO_4_indicateurs" and not r.TOUS:
            continue
        for lab, (a, b_) in (("etude", S), ("controle", C)):
            for L in cfg["levers"]:
                ends, dds, cuts = [], [], 0
                for pr in PAIRS:
                    df = data[pr]; net, _, p = store[(r.famille, r["mode"], r.duree, r.params, pr)]
                    x = df[a:b_]; i0 = df.index.get_indexer([x.index[0]])[0]
                    eq, nc = leverage_run(x, p[i0:i0 + len(x)], net.to_numpy()[i0:i0 + len(x)], L)
                    ends.append(eq.iloc[-1]); dds.append((eq / eq.cummax() - 1).min() * 100); cuts += nc
                lev.append({"tf": tf, "famille": r.famille, "mode": r["mode"], "duree": r.duree, "params": r.params,
                            "periode": lab, "levier": L, "100€_fin_moy": np.mean(ends), "pire_paire_€": np.min(ends),
                            "perte_max_moy_%": np.mean(dds), "coupures": cuts})
    lv = pd.DataFrame(lev)
    lv.to_csv(os.path.join(HERE, "results", f"EXP17_{tf}_levier.csv"), index=False)
    print(lv.round(1).to_string(index=False), flush=True)
    return s, lv


if __name__ == "__main__":
    for tf in ("1d", "1h"):
        run_set(tf)
