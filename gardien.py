"""
ORION GARDIEN v1 — signal de tendance journalier (étape 1 : LECTURE SEULE).

Règle validée dans le laboratoire (EXP02/EXP03, voir docs/LAB_JOURNAL.md) :
  - ACHAT  : EMA20 > EMA50 ET clôture > EMA200 (bougies journalières BTC/EUR Kraken)
  - VENTE  : EMA20 < EMA50
  - entre les deux : on garde la position précédente.

Ce module ne passe AUCUN ordre. Il calcule seulement la position que le gardien
devrait avoir, à partir des bougies journalières CLÔTURÉES de Kraken.

Pas de dépendance lourde (pas de pandas) : calculs en Python pur. Un test vérifie
que les résultats sont identiques à ceux du laboratoire (tests/test_gardien.py).
"""
from __future__ import annotations

import json
import time
import urllib.request
from typing import Callable, List, Optional, Tuple

FAST, SLOW, TREND = 20, 50, 200
DAY_SEC = 86400
KRAKEN_OHLC_URL = "https://api.kraken.com/0/public/OHLC?pair={pair}&interval=1440"
MIN_CANDLES = TREND + 50  # assez d'historique pour que l'EMA200 soit fiable

# Bougie : (horodatage d'ouverture UTC en secondes, ouverture, plus haut, plus bas, clôture).
# Les tests peuvent fournir des bougies réduites (horodatage, clôture) : la clôture est TOUJOURS le dernier élément.
Candle = Tuple[float, ...]
STOP_ATR_K = 12.0  # stop de protection : plus haut depuis l'achat − 12 × ATR14 (EXP06, décision du 22/11/2026)
ATR_N = 14


def ema(values: List[float], span: int) -> List[float]:
    """Moyenne mobile exponentielle (identique à pandas ewm(span, adjust=False))."""
    alpha = 2.0 / (span + 1.0)
    out: List[float] = []
    e: Optional[float] = None
    for v in values:
        e = v if e is None else alpha * v + (1.0 - alpha) * e
        out.append(e)
    return out


def fetch_daily_candles(pair: str = "XBTEUR", now: Optional[float] = None,
                        opener: Callable = urllib.request.urlopen) -> List[Candle]:
    """Bougies journalières Kraken, en ne gardant que celles qui sont CLÔTURÉES."""
    with opener(KRAKEN_OHLC_URL.format(pair=pair), timeout=20) as r:
        payload = json.load(r)
    if payload.get("error"):
        raise RuntimeError(f"Kraken OHLC: {payload['error']}")
    key = next(k for k in payload["result"] if k != "last")
    now = time.time() if now is None else now
    candles = [(int(row[0]), float(row[1]), float(row[2]), float(row[3]), float(row[4]))
               for row in payload["result"][key]]
    return [c for c in candles if c[0] + DAY_SEC <= now]


def high_low(c: Candle) -> Tuple[float, float]:
    """Plus haut et plus bas d'une bougie (une bougie réduite n'a que sa clôture)."""
    return (c[2], c[3]) if len(c) >= 5 else (c[-1], c[-1])


def ohlc(c: Candle) -> Tuple[float, float, float, float]:
    """(ouverture, plus haut, plus bas, clôture) d'une bougie (une bougie réduite n'a que sa clôture)."""
    return (c[1], c[2], c[3], c[4]) if len(c) >= 5 else (c[-1], c[-1], c[-1], c[-1])


def atr(candles: List[Candle], n: int = ATR_N) -> List[float]:
    """ATR (moyenne de Wilder du « vrai range »), identique à lab/engine.atr (pandas ewm alpha=1/n, adjust=False)."""
    out: List[float] = []
    a: Optional[float] = None
    prev_close: Optional[float] = None
    for c in candles:
        h, l = high_low(c)
        tr = h - l if prev_close is None else max(h - l, abs(h - prev_close), abs(l - prev_close))
        a = tr if a is None else a + (tr - a) / n
        out.append(a)
        prev_close = c[-1]
    return out


def _replay(candles: List[Candle], fast: int = FAST, slow: int = SLOW):
    """Rejoue la règle jour par jour. Renvoie les EMA et la position après chaque clôture.
    fast / slow : réglage des moyennes (par défaut celui du gardien réel, 20/50)."""
    if len(candles) < MIN_CANDLES:
        raise ValueError(f"historique insuffisant ({len(candles)} bougies, {MIN_CANDLES} nécessaires)")
    closes = [c[-1] for c in candles]
    ef, es, et = ema(closes, fast), ema(closes, slow), ema(closes, TREND)
    positions: List[bool] = []
    in_pos = False
    last_change: Optional[int] = None
    for i, cd in enumerate(candles):
        ts, close = cd[0], cd[-1]
        if i >= TREND:  # avant : période de chauffe de l'EMA200
            if not in_pos and ef[i] > es[i] and close > et[i]:
                in_pos, last_change = True, ts
            elif in_pos and ef[i] < es[i]:
                in_pos, last_change = False, ts
        positions.append(in_pos)
    return ef, es, et, positions, last_change


def daily_history(candles: List[Candle], days: int = 30) -> List[dict]:
    """Journal des décisions des derniers jours (du plus récent au plus ancien)."""
    ef, es, et, pos, _ = _replay(candles)
    out = []
    for i in range(len(candles) - 1, max(len(candles) - 1 - days, 0), -1):
        ts, close = candles[i][0], candles[i][-1]
        out.append({
            "jour_cloture_utc": time.strftime("%Y-%m-%d", time.gmtime(ts)),
            "cloture": round(close, 2), "ema20": round(ef[i], 2), "ema50": round(es[i], 2), "ema200": round(et[i], 2),
            "position": "ACHETEUR (BTC)" if pos[i] else "EN EUROS",
            "changement": pos[i] != pos[i - 1],
        })
    return out


def compute_signal(candles: List[Candle]) -> dict:
    """Rejoue la règle sur tout l'historique et renvoie l'état du gardien au dernier jour clôturé."""
    ef, es, et, positions, last_change = _replay(candles)
    in_pos = positions[-1]
    ts, close = candles[-1][0], candles[-1][-1]
    f, s, t = ef[-1], es[-1], et[-1]
    buy_ok = f > s and close > t
    day = time.strftime("%Y-%m-%d", time.gmtime(ts))
    if in_pos:
        explication = ("Tendance haussière : le gardien est (ou serait) investi en BTC. "
                       "Il revendra quand l'EMA20 repassera sous l'EMA50.")
    elif buy_ok:  # ne devrait pas arriver : l'achat est déclenché dès que les conditions sont réunies
        explication = "Conditions d'achat réunies."
    else:
        manque = []
        if not f > s:
            manque.append(f"EMA20 ({f:,.0f} €) doit repasser au-dessus de l'EMA50 ({s:,.0f} €)")
        if not close > t:
            manque.append(f"le prix ({close:,.0f} €) doit repasser au-dessus de l'EMA200 ({t:,.0f} €)")
        explication = "Le gardien reste en euros. Pour acheter : " + " et ".join(manque) + "."
    return {
        "regle": f"ORION GARDIEN v1 — EMA{FAST}/EMA{SLOW} + filtre EMA{TREND}, journalier",
        "jour_cloture_utc": day,
        "cloture": round(close, 2),
        "ema20": round(f, 2),
        "ema50": round(s, 2),
        "ema200": round(t, 2),
        "ema20_au_dessus_ema50": f > s,
        "prix_au_dessus_ema200": close > t,
        "position_theorique": "ACHETEUR (BTC)" if in_pos else "EN EUROS",
        "dernier_changement_utc": time.strftime("%Y-%m-%d", time.gmtime(last_change)) if last_change else None,
        "explication": explication.replace(",", " "),
        "bougies_utilisees": len(candles),
        "ordres": "aucun (étape 1 : lecture seule)",
    }


# ---------------------------------------------------------------------------------------------------------------
# Variante RAPIDE (EMA10/30 + EMA200), SIMULATION UNIQUEMENT (option A du 01/12/2026, EXP12).
# Le gardien réel continue d'utiliser FAST/SLOW = 20/50.
RAPIDE_FAST, RAPIDE_SLOW = 10, 30


def variant_signal(candles: List[Candle], fast: int = RAPIDE_FAST, slow: int = RAPIDE_SLOW) -> dict:
    """Signal d'une variante (mêmes règles que le gardien, autres moyennes), au format attendu par gardien_sim.apply_signal.
    Les clés « ema20_au_dessus_ema50 » signifient ici « EMA rapide au-dessus de la lente »."""
    ef, es, et, positions, last_change = _replay(candles, fast, slow)
    ts, close = candles[-1][0], candles[-1][-1]
    return {
        "regle": f"VARIANTE RAPIDE (simulation) — EMA{fast}/EMA{slow} + filtre EMA{TREND}, journalier",
        "jour_cloture_utc": time.strftime("%Y-%m-%d", time.gmtime(ts)),
        "cloture": round(close, 2),
        f"ema{fast}": round(ef[-1], 2), f"ema{slow}": round(es[-1], 2), "ema200": round(et[-1], 2),
        "ema20_au_dessus_ema50": ef[-1] > es[-1],
        "prix_au_dessus_ema200": close > et[-1],
        "position_theorique": "ACHETEUR (BTC)" if positions[-1] else "EN EUROS",
        "dernier_changement_utc": time.strftime("%Y-%m-%d", time.gmtime(last_change)) if last_change else None,
    }


def heikin_ashi(candles: List[Candle]) -> List[Tuple[float, float, float]]:
    """Bougies Heikin Ashi (ouverture HA, clôture HA, plus bas HA), identiques à lab/exp09_indicateurs_aegis.heikin_ashi."""
    out: List[Tuple[float, float, float]] = []
    ha_o = prev_c = None
    for c in candles:
        o, h, l, cl = ohlc(c)
        ha_c = (o + h + l + cl) / 4
        ha_o = (o + cl) / 2 if ha_o is None else (ha_o + prev_c) / 2
        out.append((ha_o, ha_c, min(l, ha_o, ha_c)))
        prev_c = ha_c
    return out


def heikin_ashi_info(candles: List[Candle]) -> dict:
    """Bougie Heikin Ashi journalière du dernier jour clôturé (INFORMATION seulement : n'intervient dans aucune
    décision — EXP09 et EXP13 ont montré qu'en règle automatique elle n'améliore pas le gardien)."""
    full = [c for c in candles if len(c) >= 5]
    if len(full) < 2:
        return {"disponible": False}
    ha = heikin_ashi(full)
    colors = ["verte" if hc > ho else "rouge" if hc < ho else "neutre" for ho, hc, _ in ha]
    ha_o, _, ha_l = ha[-1]
    last = colors[-1]
    n = 0
    for col in reversed(colors):
        if col != last:
            break
        n += 1
    return {
        "disponible": True,
        "couleur": last,
        "jours_consecutifs": n,
        "sans_meche_basse": bool(last == "verte" and ha_l >= ha_o - 1e-9),
        "a_savoir": "Indicateur affiché pour information ; il ne déclenche aucun ordre (laboratoire EXP09 / EXP13).",
    }
