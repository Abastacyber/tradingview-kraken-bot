"""
EXPÉRIENCE 21 — Taux réels (fonds TIP) et dollar (DXY) comme filtre pour détenir l'or (en euros).

Critère fixé AVANT : docs/thunder/EXP21_CRITERES_OR_TAUX_DOLLAR.md (13/12/2026).
Décision chaque vendredi (clôture), exécution le jour de bourse suivant ; 0,40 % par conversion ; garde 0,12 %/an quand en or.

Lancer : python lab/exp21_or_taux_dollar.py
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.request

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from exp08_taille_volatilite import calmar  # noqa: E402
from exp18_or_gardien import gold_eur  # noqa: E402

IS, OOS = ("2004-01-01", "2015-12-31"), ("2016-01-01", "2026-11-30")
NS = [21, 63, 126, 252]
FEE, CUSTODY = 0.004, 0.0012


def yahoo_adj(sym):
    cache = os.path.join(HERE, "data", "yahoo", f"{sym}_adj.csv")
    if not os.path.exists(cache) or time.time() - os.path.getmtime(cache) > 7 * 86400:
        url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=946684800"
               f"&period2={int(time.time())}&interval=1d")
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
            res = json.loads(r.read())["chart"]["result"][0]
        adj = res["indicators"].get("adjclose", [{}])[0].get("adjclose") or res["indicators"]["quote"][0]["close"]
        s = pd.Series(adj, index=pd.to_datetime(res["timestamp"], unit="s", utc=True).normalize(), name="close").dropna()
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        s.to_csv(cache)
    s = pd.read_csv(cache, index_col=0, parse_dates=True).iloc[:, 0]
    return s[~s.index.duplicated()].sort_index()


def backtest(px, hold):
    """px : or en euros (clôtures) ; hold : booléen décidé à la clôture du jour t, appliqué à partir de t+1."""
    r = px.pct_change().fillna(0.0).to_numpy()
    h = hold.shift(1).fillna(False).to_numpy(dtype=bool)
    eq = np.empty(len(r)); E = 1.0; prev = False; switches = 0; day = (1 - CUSTODY) ** (1 / 252)
    for i in range(len(r)):
        if h[i] != prev:
            E *= (1 - FEE); switches += 1
        if h[i]:
            E *= (1 + r[i]) * day
        eq[i] = E; prev = h[i]
    return pd.Series(eq, index=px.index), switches


def weekly(signal):
    """Ne change la décision que le vendredi (sinon garde la décision précédente)."""
    s = signal.where(signal.index.dayofweek == 4)
    return s.ffill().fillna(False).astype(bool)


def main():
    g = gold_eur().close
    tip = yahoo_adj("TIP").reindex(g.index).ffill()
    dxy = yahoo_adj("DX-Y.NYB").reindex(g.index).ffill()
    df = pd.concat({"or": g, "tip": tip, "dxy": dxy}, axis=1).dropna()["2003-01-01":"2026-11-30"]
    print(f"données : {df.index[0].date()} → {df.index[-1].date()} ({len(df)} jours)")
    bh, _ = backtest(df["or"], pd.Series(True, index=df.index))
    ref = {p: calmar(bh.loc[a:b]) for p, (a, b) in (("etude", IS), ("controle", OOS))}
    print("Or gardé :", {p: f"{v[0]:.1f} %/an, perte max {v[1]:.1f} %, ratio {v[2]:.2f}" for p, v in ref.items()})
    rows = []
    for n in NS:
        f1 = df.tip.pct_change(n) > 0
        f2 = df.dxy.pct_change(n) < 0
        for name, sig in (("F1 taux réels en baisse", f1), ("F2 dollar en baisse", f2),
                          ("F3 au moins un des deux", f1 | f2), ("F4 les deux", f1 & f2)):
            hold = weekly(sig)
            eq, sw = backtest(df["or"], hold)
            rec = {"variante": name, "N": n, "conversions": sw}
            ok = True
            for p, (a, b) in (("etude", IS), ("controle", OOS)):
                c = calmar(eq.loc[a:b])
                rec.update({f"{p}_%an": c[0], f"{p}_dd": c[1], f"{p}_ratio": c[2],
                            f"{p}_expo_%": hold.loc[a:b].mean() * 100})
                ok = ok and c[2] > ref[p][2]
            rec["meilleur"] = ok
            rows.append(rec)
    r = pd.DataFrame(rows)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    r.to_csv(os.path.join(HERE, "results", "EXP21_reglages.csv"), index=False)
    pd.set_option("display.width", 220)
    print(r.round(2).to_string(index=False))
    global FEE
    for name in r.variante.unique():
        wins = r[r.variante == name].meilleur.sum()
        f1 = df.tip.pct_change(63) > 0; f2 = df.dxy.pct_change(63) < 0
        sig = {"F1 taux réels en baisse": f1, "F2 dollar en baisse": f2,
               "F3 au moins un des deux": f1 | f2, "F4 les deux": f1 & f2}[name]
        old = FEE; FEE = 0.008
        eq2, _ = backtest(df["or"], weekly(sig)); FEE = old
        bh2 = backtest(df["or"], pd.Series(True, index=df.index))[0]
        prud = all(calmar(eq2.loc[a:b])[2] > calmar(bh2.loc[a:b])[2] for a, b in (IS, OOS))
        print(f"{name} : {wins}/4 réglages meilleurs ; frais doublés (N=63) encore meilleur : {prud} → "
              f"{'ACCEPTÉ' if wins >= 3 and prud else 'REJETÉ'}")


if __name__ == "__main__":
    main()
