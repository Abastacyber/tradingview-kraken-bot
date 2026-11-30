"""
EXPÉRIENCE 08 — Taille de position selon la volatilité (gardien long, stop 12 ATR, comme en réel).

Aujourd'hui le gardien investit 100 % de son enveloppe à chaque achat. On teste : investir MOINS quand le
marché est très agité, PLUS quand il est calme. La part est fixée le jour de l'achat et ne bouge plus
pendant le trade (pas d'ordres supplémentaires = pas de frais supplémentaires). Le reste reste en euros.

Variantes fixées AVANT de regarder :
  - 100 % (gardien actuel).
  - Cible de volatilité 40 % / an : part = min(1, 40 % ÷ volatilité réalisée sur 30 jours, annualisée).
  - Cible de volatilité 60 % / an : idem avec 60 %.
  - Risque fixe : part = min(1, 15 % ÷ distance du stop 12 ATR) → perdre au plus ≈ 15 % de l'enveloppe si le stop saute.
  - Pour chaque variante : un « témoin » qui investit TOUJOURS la même part, égale à la part moyenne de la variante.
    (Miser moins réduit mécaniquement pertes ET gains : la variante doit faire mieux que ce témoin.)

Critère (Calmar = rendement annuel ÷ |perte max|) : la variante bat le 100 % ET son témoin, sur l'étude (2020-2023)
ET le contrôle (2024-2026), pour la majorité des 16 réglages, sur BTC ET ETH. Sinon : rejetée.
Frais : ordres limit 0,40 % (comme en réel) ; stop = immédiat 0,80 % + 0,5 % de glissement.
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

IS, OOS = ("2020-01-01", "2023-12-31"), ("2024-01-01", "2100-01-01")
GRID = list(itertools.product((10, 15, 20, 30), (40, 50, 75, 100)))
FEE, SLIP = 0.004, 0.0
STOP_FEE, STOP_SLIP, STOP_K = 0.008, 0.005, 12.0


def atr(d, n=14):
    pc = d.close.shift(1)
    tr = pd.concat([d.high - d.low, (d.high - pc).abs(), (d.low - pc).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def fractions(d):
    vol = np.log(d.close).diff().rolling(30).std() * np.sqrt(365)
    stop_dist = (STOP_K * atr(d)) / d.close
    return {
        "100 % (actuel)": pd.Series(1.0, index=d.index),
        "cible volatilité 40 %": (0.40 / vol).clip(upper=1.0).fillna(1.0),
        "cible volatilité 60 %": (0.60 / vol).clip(upper=1.0).fillna(1.0),
        "risque fixe 15 % (stop 12 ATR)": (0.15 / stop_dist).clip(upper=1.0).fillna(1.0),
    }


def simulate(d, fast, slow, frac):
    """Gardien long, entrée « état », sortie EMA rapide < lente, stop suiveur 12 ATR. Renvoie (équité, parts utilisées)."""
    f, s, t = S.ema(d.close, fast), S.ema(d.close, slow), S.ema(d.close, 200)
    ok = ((f > s) & (d.close > t)).to_numpy()
    out = (f < s).to_numpy()
    o, h, l, c = (d[k].to_numpy() for k in ("open", "high", "low", "close"))
    a = atr(d).to_numpy()
    fr = frac.to_numpy()
    eq = np.empty(len(d))
    cash, rest, qty, ext, stop, in_pos, pending, pend_frac = 1.0, 0.0, 0.0, 0.0, 0.0, False, 0, 1.0
    used = []
    for i in range(len(d)):
        if pending == 1 and not in_pos:
            invest = cash * pend_frac
            rest = cash - invest
            p = o[i] * (1 + SLIP)
            qty = invest * (1 - FEE) / p
            in_pos, ext, stop = True, h[i], o[i] - STOP_K * a[i - 1]
            used.append(pend_frac)
        elif pending == 2 and in_pos:
            cash = rest + qty * o[i] * (1 - SLIP) * (1 - FEE)
            in_pos, qty, rest = False, 0.0, 0.0
        pending = 0
        if in_pos and l[i] <= stop:
            cash = rest + qty * min(o[i], stop) * (1 - STOP_SLIP) * (1 - STOP_FEE)
            in_pos, qty, rest = False, 0.0, 0.0
        if in_pos:
            ext = max(ext, h[i]); stop = max(stop, ext - STOP_K * a[i])
            if out[i]:
                pending = 2
        elif i >= 200 and ok[i]:
            pending, pend_frac = 1, float(fr[i])
        eq[i] = rest + qty * c[i] * (1 - FEE) if in_pos else cash
    return pd.Series(eq, index=d.index), used


def calmar(eq):
    e = eq / eq.iloc[0]
    years = max((e.index[-1] - e.index[0]).days / 365.25, 1e-9)
    cagr = e.iloc[-1] ** (1 / years) - 1
    dd = (e / e.cummax() - 1).min()
    return cagr * 100, dd * 100, (cagr / abs(dd)) if dd < 0 else np.inf


def md(df):
    cols = list(df.columns)
    return ("| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
            + "\n".join("| " + " | ".join(str(v) for v in r) + " |" for r in df.values))


def main():
    rows = []
    for asset, sym in (("BTC", "BTCEUR"), ("ETH", "ETHEUR")):
        d = data.load("1d", start=(2020, 1), sym=sym)
        fracs = fractions(d)
        for pname, (a, b) in (("étude 2020-2023", IS), ("contrôle 2024-2026", OOS)):
            res = {}
            for fast, slow in GRID:
                base_eq, _ = simulate(d, fast, slow, fracs["100 % (actuel)"])
                base = calmar(base_eq.loc[a:b])
                res.setdefault("100 % (actuel)", []).append(base + (1.0, np.nan, np.nan))
                for name, fr in fracs.items():
                    if name.startswith("100"):
                        continue
                    eq, used = simulate(d, fast, slow, fr)
                    m = calmar(eq.loc[a:b])
                    avg = float(np.mean(used)) if used else 1.0
                    w_eq, _ = simulate(d, fast, slow, pd.Series(avg, index=d.index))
                    w = calmar(w_eq.loc[a:b])
                    res.setdefault(name, []).append(m + (avg, m[2] > base[2], m[2] > w[2]))
                    res.setdefault(f"   témoin : toujours {avg:.0%} — {name}", []).append(w + (avg, np.nan, np.nan))
            for name, vals in res.items():
                if name.startswith("   témoin"):
                    continue
                v = np.array(vals, dtype=float)
                is_var = not name.startswith("100")
                tem = np.array([x for k, xs in res.items() if k.startswith("   témoin") and k.endswith(name) for x in xs], dtype=float) if is_var else None
                rows.append({
                    "marché": asset, "période": pname, "taille de position": name,
                    "part investie moyenne": f"{np.nanmean(v[:, 3]):.0%}",
                    "rendement annuel médian %": round(float(np.nanmedian(v[:, 0])), 1),
                    "perte max médiane %": round(float(np.nanmedian(v[:, 1])), 1),
                    "Calmar médian": round(float(np.nanmedian(v[:, 2])), 2),
                    "Calmar du témoin (même part fixe)": round(float(np.nanmedian(tem[:, 2])), 2) if is_var else "—",
                    "% réglages > 100 %": int(round(100 * np.nanmean(v[:, 4]))) if is_var else "—",
                    "% réglages > témoin": int(round(100 * np.nanmean(v[:, 5]))) if is_var else "—",
                })
    res_dir = os.path.join(HERE, "results"); os.makedirs(res_dir, exist_ok=True)
    out = [f"# EXPÉRIENCE 08 — Taille de position selon la volatilité ({date.today().isoformat()})", "",
           "Gardien long (EMA rapide/lente + EMA200, journalier), stop suiveur 12 ATR, 16 réglages voisins.",
           "Calmar = rendement annuel ÷ |perte maximale| (plus c'est haut, mieux c'est).", "",
           md(pd.DataFrame(rows)), ""]
    path = os.path.join(res_dir, "EXP08_taille_volatilite.md")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print(path)


if __name__ == "__main__":
    main()
