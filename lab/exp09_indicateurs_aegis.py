"""
EXPÉRIENCE 09 — Les indicateurs AEGIS aident-ils le gardien à mieux choisir son jour d'entrée ?

Le gardien achète dès que ses conditions sont réunies (EMA rapide > lente ET prix > EMA200, journalier).
Ici, un indicateur AEGIS sert de « feu vert supplémentaire » : tant que le gardien est au vert, on n'achète
que le jour où l'indicateur confirme. Si la tendance se termine avant la confirmation, l'achat est annulé.
Les sorties ne changent pas (EMA rapide < lente, stop suiveur 12 ATR chez Kraken).

Variantes fixées AVANT de regarder (bougies journalières, réglages classiques AEGIS) :
  A1 Heikin Ashi vert                     : bougie HA haussière (clôture HA > ouverture HA).
  A2 Heikin Ashi vert « fort »            : bougie HA haussière SANS mèche basse (signe de tendance forte).
  A3 Bollinger : repli vers le milieu     : clôture ≤ moyenne 20 jours (acheter un repli, meilleur prix).
  A4 Bollinger : pas d'excès              : clôture ≤ bande haute (20 jours, 2 écarts-types) — n'achète pas un prix « étiré ».
  A5 MACD (12/26/9) positif               : histogramme MACD > 0 (élan confirmé).
  A6 Connors RSI : repli                  : RSI 2 jours < 30 (petit repli dans la tendance).

Critère : meilleur Calmar (rendement annuel ÷ |perte max|) que le gardien seul, étude 2020-2023 ET contrôle 2024-2026,
pour la majorité des 16 réglages, sur BTC ET ETH. Frais : limit 0,40 % ; stop = immédiat 0,80 % + 0,5 % de glissement.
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

IS, OOS = ("2020-01-01", "2023-12-31"), ("2024-01-01", "2100-01-01")
GRID = list(itertools.product((10, 15, 20, 30), (40, 50, 75, 100)))
FEE, STOP_FEE, STOP_SLIP, STOP_K = 0.004, 0.008, 0.005, 12.0


def heikin_ashi(d):
    ha_c = (d.open + d.high + d.low + d.close) / 4
    ha_o = np.empty(len(d))
    ha_o[0] = (d.open.iloc[0] + d.close.iloc[0]) / 2
    hc = ha_c.to_numpy()
    for i in range(1, len(d)):
        ha_o[i] = (ha_o[i - 1] + hc[i - 1]) / 2
    ha_o = pd.Series(ha_o, index=d.index)
    ha_l = pd.concat([d.low, ha_o, ha_c], axis=1).min(axis=1)
    return ha_o, ha_c, ha_l


def aegis_filters(d):
    ha_o, ha_c, ha_l = heikin_ashi(d)
    mid = d.close.rolling(20).mean()
    up = mid + 2 * d.close.rolling(20).std()
    macd = S.ema(d.close, 12) - S.ema(d.close, 26)
    hist = macd - S.ema(macd, 9)
    return {
        "A1 Heikin Ashi vert": ha_c > ha_o,
        "A2 Heikin Ashi vert fort (sans mèche basse)": (ha_c > ha_o) & (ha_l >= ha_o - 1e-9),
        "A3 Bollinger : repli vers le milieu": d.close <= mid,
        "A4 Bollinger : pas au-dessus de la bande haute": d.close <= up,
        "A5 MACD histogramme > 0": hist > 0,
        "A6 Connors RSI 2 jours < 30": S.rsi(d.close, 2) < 30,
    }


def simulate(d, fast, slow, extra=None):
    f, s, t = S.ema(d.close, fast), S.ema(d.close, slow), S.ema(d.close, 200)
    ok = ((f > s) & (d.close > t))
    if extra is not None:
        ok = ok & extra.fillna(False)
    ok = ok.to_numpy()
    out = (f < s).to_numpy()
    o, h, l, c = (d[k].to_numpy() for k in ("open", "high", "low", "close"))
    a = atr(d).to_numpy()
    eq = np.empty(len(d))
    cash, qty, ext, stop, in_pos, pending = 1.0, 0.0, 0.0, 0.0, False, 0
    entries = []
    for i in range(len(d)):
        if pending == 1 and not in_pos:
            qty = cash * (1 - FEE) / o[i]
            in_pos, ext, stop = True, h[i], o[i] - STOP_K * a[i - 1]
            entries.append((d.index[i], o[i]))
        elif pending == 2 and in_pos:
            cash = qty * o[i] * (1 - FEE)
            in_pos, qty = False, 0.0
        pending = 0
        if in_pos and l[i] <= stop:
            cash = qty * min(o[i], stop) * (1 - STOP_SLIP) * (1 - STOP_FEE)
            in_pos, qty = False, 0.0
        if in_pos:
            ext = max(ext, h[i]); stop = max(stop, ext - STOP_K * a[i])
            if out[i]:
                pending = 2
        elif i >= 200 and ok[i]:
            pending = 1
        eq[i] = qty * c[i] * (1 - FEE) if in_pos else cash
    return pd.Series(eq, index=d.index), entries


def main():
    rows = []
    for asset, sym in (("BTC", "BTCEUR"), ("ETH", "ETHEUR")):
        d = data.load("1d", start=(2020, 1), sym=sym)
        filters = aegis_filters(d)
        for pname, (a, b) in (("étude 2020-2023", IS), ("contrôle 2024-2026", OOS)):
            base_vals, var_vals = [], {k: [] for k in filters}
            base_n, var_n = [], {k: [] for k in filters}
            for fast, slow in GRID:
                beq, ben = simulate(d, fast, slow)
                bm = calmar(beq.loc[a:b])
                base_vals.append(bm)
                base_n.append(sum(1 for t_, _ in ben if a <= str(t_.date()) <= b))
                for name, flt in filters.items():
                    eq, en = simulate(d, fast, slow, flt)
                    var_vals[name].append(calmar(eq.loc[a:b]) + (calmar(eq.loc[a:b])[2] > bm[2],))
                    var_n[name].append(sum(1 for t_, _ in en if a <= str(t_.date()) <= b))
            bv = np.array(base_vals, dtype=float)
            rows.append({"marché": asset, "période": pname, "entrée": "gardien seul (actuel)",
                         "rendement annuel médian %": round(float(np.median(bv[:, 0])), 1),
                         "perte max médiane %": round(float(np.median(bv[:, 1])), 1),
                         "Calmar médian": round(float(np.median(bv[:, 2])), 2),
                         "achats (médiane)": int(np.median(base_n)), "% réglages > gardien seul": "—"})
            for name in filters:
                v = np.array(var_vals[name], dtype=float)
                rows.append({"marché": asset, "période": pname, "entrée": name,
                             "rendement annuel médian %": round(float(np.median(v[:, 0])), 1),
                             "perte max médiane %": round(float(np.median(v[:, 1])), 1),
                             "Calmar médian": round(float(np.median(v[:, 2])), 2),
                             "achats (médiane)": int(np.median(var_n[name])),
                             "% réglages > gardien seul": int(round(100 * np.mean(v[:, 3])))})
    res_dir = os.path.join(HERE, "results"); os.makedirs(res_dir, exist_ok=True)
    out = [f"# EXPÉRIENCE 09 — Indicateurs AEGIS pour le jour d'entrée ({date.today().isoformat()})", "",
           "Gardien (EMA rapide/lente + EMA200, journalier, stop 12 ATR) ; l'indicateur AEGIS doit confirmer le jour de l'achat.",
           "16 réglages voisins. Calmar = rendement annuel ÷ |perte maximale|.", "",
           md(pd.DataFrame(rows)), ""]
    path = os.path.join(res_dir, "EXP09_indicateurs_aegis.md")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print(path)


if __name__ == "__main__":
    main()
