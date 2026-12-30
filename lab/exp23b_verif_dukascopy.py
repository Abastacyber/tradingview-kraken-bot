"""
ORION THUNDER — EXP23b : vérification d'EXP23 sur l'or AU COMPTANT (XAU/USD Dukascopy, bougies 1 h), contrôle 2024 → 11/2026.

Mêmes règles qu'EXP23 (achat seulement, filtre T1 / T2 calculé sur le dernier jour clôturé — tendance journalière prise sur PAXG,
même prix de l'or, pour disposer de 200 jours d'historique). Plus proche du CFD eToro que le jeton PAXG.

Lancer (après lab/data_dukascopy.py) : python lab/exp23b_verif_dukascopy.py
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data_dukascopy  # noqa: E402
from exp19_afyh_gold import CONTROL, bricks, equity, run, summary  # noqa: E402
from exp23_afyh_achat_tendance import daily_gold, trend_masks  # noqa: E402


def main():
    h = data_dukascopy.load("2023-10-01", CONTROL[1])
    print(f"Dukascopy XAU/USD 1 h : {len(h)} bougies, {h.index[0]} → {h.index[-1]}")
    L, S, atr = bricks(h)
    masks = trend_masks(h, daily_gold())
    rows = []
    for tname, ok in masks.items():
        for use_tp in (True, False):
            t = run(h, np.where(ok, L, 0), np.zeros_like(S), atr, 2, 1.5, 1.0, use_tp)
            ct = t[t.time >= CONTROL[0]]
            s = summary(ct)
            e = equity(ct, 10)
            rows.append({"filtre": tname, "sortie": "TP 2R ou stop" if use_tp else "stop suiveur seul",
                         **{k: s.get(k) for k in ("trades", "total_%", "dd_%", "pf", "gagnants_%", "brut_moy_%")},
                         "levier10_fin_€": e.iloc[-1], "levier10_dd_%": (e / e.cummax() - 1).min() * 100})
    r = pd.DataFrame(rows)
    r.to_csv(os.path.join(HERE, "results", "EXP23b_verif_dukascopy.csv"), index=False)
    pd.set_option("display.width", 200)
    print(r.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
