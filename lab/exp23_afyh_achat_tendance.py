"""
ORION THUNDER — EXP23 : script « AFYH GOLD » en ACHAT SEULEMENT, filtré par la tendance journalière de l'or.

Critères fixés AVANT : docs/thunder/EXP23_CRITERES_AFYH_ACHAT_TENDANCE.md (30/12/2026).
Réutilise EXP19 (mêmes briques, mêmes sorties, mêmes coûts). Filtre de tendance calculé sur le DERNIER JOUR CLÔTURÉ.

Lancer : python lab/exp23_afyh_achat_tendance.py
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
from exp08_taille_volatilite import calmar  # noqa: E402
from exp14_thunder_intraday import ema  # noqa: E402
from exp19_afyh_gold import COST, CONTROL, NIGHT, STUDY, bricks, equity, load, run, summary  # noqa: E402

RNG = np.random.default_rng(23)


def daily_gold():
    base = data.load("15m", start=(2020, 8), end=(2026, 11), sym="PAXGUSDT")
    return data.resample(base, "1D")


def trend_masks(df, daily):
    """Masques T1 / T2 évalués sur le dernier jour clôturé (décalage d'un jour), projetés sur les bougies intraday."""
    c = daily.close
    t1 = (c > ema(c, 200))
    t2 = (ema(c, 20) > ema(c, 50)) & (c > ema(c, 200))
    out = {}
    for name, m in (("T1 prix > EMA200", t1), ("T2 règle du gardien", t2)):
        m = m.shift(1).fillna(False)                       # le jour J utilise la clôture de J-1
        day = df.index.floor("1D")
        out[name] = m.reindex(day).fillna(False).to_numpy(dtype=bool)
    return out


def random99_long(df, t, ok, cost):
    c = df.close.to_numpy(); d = t.bars.to_numpy(); n = len(t)
    pool = np.flatnonzero(ok[: len(c) - d.max() - 1])
    sims = []
    for _ in range(1000):
        s = RNG.choice(pool, n)
        sims.append((c[s + d] / c[s] - 1).mean() - cost)
    return np.percentile(sims, 99) * 100


def main():
    daily = daily_gold()
    rows = []
    for tf in ("15m", "1h"):
        df = load(tf); L, S, atr = bricks(df)
        masks = trend_masks(df, daily)
        S0 = np.zeros_like(S)                              # achat seulement
        print(f"{tf}: {len(df)} bougies", flush=True)
        for (tname, ok), use_tp in itertools.product(masks.items(), (True, False)):
            Lf = np.where(ok, L, 0)
            grid = []
            for need, slk, trk in itertools.product((1, 2, 3), (1.0, 1.5, 2.0), (0.5, 1.0, 1.5)):
                t = run(df, Lf, S0, atr, need, slk, trk, use_tp)
                grid.append(((need, slk, trk), summary(t[t.time <= STUDY[1]]), summary(t[t.time >= CONTROL[0]]), t))
            plateau = np.mean([(g[1].get("total_%", -1) > 0) and (g[2].get("total_%", -1) > 0) for g in grid])
            base = [g for g in grid if g[0] == (2, 1.5, 1.0)][0]
            t = base[3]; ct = t[t.time >= CONTROL[0]]; s = base[2]
            tp_ = run(df, Lf, S0, atr, 2, 1.5, 1.0, use_tp, cost=2 * COST, night=2 * NIGHT)
            prud = summary(tp_[tp_.time >= CONTROL[0]])
            yrs = {y: summary(ct[ct.time.dt.year == y]).get("total_%", 0) for y in (2024, 2025, 2026)}
            ci = df.index >= CONTROL[0]
            thr = random99_long(df[ci], ct, ok[ci], COST) if len(ct) > 30 else np.nan
            if not s.get("trades"):
                s = {"trades": 0, "total_%": 0, "dd_%": 0, "pf": 0, "brut_moy_%": 0, "net_moy_%": 0, "gagnants_%": 0}
            crit = {"C1": s["total_%"] > 0 and s["pf"] >= 1.2, "C2": prud.get("total_%", -1) > 0, "C3": s["trades"] >= 200,
                    "C4": s["brut_moy_%"] >= 2 * COST * 100, "C5": plateau >= 0.6,
                    "C6": sum(v > 0 for v in yrs.values()) >= 2, "C7": s["dd_%"] >= -20,
                    "C8": bool(np.isfinite(thr) and s["net_moy_%"] > thr)}
            lev = {}
            for p, x in (("etude", t[t.time <= STUDY[1]]), ("controle", ct)):
                e = equity(x, 10)
                lev[f"L10_{p}_fin_€"] = e.iloc[-1]; lev[f"L10_{p}_dd_%"] = (e / e.cummax() - 1).min() * 100
            row = {"tf": tf, "filtre": tname, "sortie": "TP 2R ou stop" if use_tp else "stop suiveur seul",
                   **{f"etude_{k}": v for k, v in base[1].items()}, **{f"ctrl_{k}": v for k, v in s.items()},
                   "prudent_ctrl_%": prud.get("total_%", np.nan), "plateau_%": plateau * 100,
                   **{f"an{y}_%": v for y, v in yrs.items()}, "hasard99_%": thr, **crit, "TOUS": all(crit.values()), **lev}
            rows.append(row)
            print(f"  {tname} | {row['sortie']}: étude {row.get('etude_total_%', 0):.1f} % · contrôle {s['total_%']:.1f} % "
                  f"(PF {s['pf']:.2f}, {s['trades']} trades, gagnants {s['gagnants_%']:.0f} %, brut {s['brut_moy_%']:.3f} %) · "
                  f"plateau {plateau * 100:.0f} % · critères {sum(crit.values())}/8 · levier 10 contrôle {lev['L10_controle_fin_€']:.0f} €",
                  flush=True)
    r = pd.DataFrame(rows)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    r.to_csv(os.path.join(HERE, "results", "EXP23_afyh_achat_tendance.csv"), index=False)
    print("\nVariantes qui passent tous les critères :", int(r.TOUS.sum()))

    # comparaisons : acheter-garder et gardien journalier sur l'or
    for p, (a, b) in (("étude", STUDY), ("contrôle", CONTROL)):
        x = daily.loc[a:b]
        bh = x.close.iloc[-1] / x.open.iloc[0] - 1
        days = (x.index[-1] - x.index[0]).days
        bh_cfd = (1 + bh) * (1 - NIGHT) ** days - 1
        g = X.simulate(daily, 20, 50)[0].loc[a:b]
        cg = calmar(g)
        print(f"{p}: acheter-garder {bh * 100:.0f} % (en CFD avec frais de nuit {bh_cfd * 100:.0f} %) ; "
              f"gardien journalier sur l'or {(g.iloc[-1] / g.iloc[0] - 1) * 100:.0f} % (perte max {cg[1]:.0f} %)")


if __name__ == "__main__":
    main()
