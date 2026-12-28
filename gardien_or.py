"""
ORION GARDIEN + OR 50/50 — portefeuille SIMULÉ (décision du propriétaire le 13/12/2026, rééquilibrage « écart > 10 points »
choisi le 28/12/2026 ; laboratoire : EXP21, docs/LAB_JOURNAL.md). AUCUN ORDRE RÉEL.

Le panier a deux parties :
  - « gardien » : un portefeuille simulé du gardien BTC, au format de gardien_sim (mêmes règles que le bot réel :
    signal EMA20/50 + EMA200, stop 12 ATR, ordres limit 0,40 %) ;
  - « or » : des PAXG (jeton adossé à l'or physique) au prix PAXG/EUR de Kraken, gardés sans frais de garde.
Une fois par mois (première vérification d'un nouveau mois, UTC), si la part de l'or s'écarte de plus de 10 points
de 50 %, on revient à 50/50 : on vend le surplus d'un côté et on achète l'autre (deux ordres simulés à 0,40 %).
Si le gardien est en euros, ce sont ses euros qui bougent ; s'il est en BTC, on vend / achète une partie de ses BTC.
"""
from __future__ import annotations

import time
from typing import Optional

import gardien_sim

GOLD_TARGET = 0.5
BAND = 0.10  # écart toléré (en part du total) avant rééquilibrage


def _month(ts: float) -> str:
    return time.strftime("%Y-%m", time.gmtime(ts))


def new_panier(capital_eur: float, gold_price: float, fee: float, now: Optional[float] = None) -> dict:
    now = time.time() if now is None else now
    half = capital_eur * GOLD_TARGET
    g = gardien_sim.new_portfolio(capital_eur - half, now=now)
    paxg = half * (1 - fee) / gold_price
    return {
        "mode": "simulation",
        "regle": "50 % gardien BTC + 50 % or (PAXG), rééquilibré si l'écart dépasse 10 points (vérifié chaque mois)",
        "capital_initial_eur": round(capital_eur, 2),
        "gardien": g,
        "or_paxg": paxg,
        "frais_or_eur": half * fee,
        "dernier_mois_verifie": _month(now),
        "reequilibrages": [],
        "cree_le_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime(now)),
    }


def values(p: dict, btc_price: float, gold_price: float):
    g = p["gardien"]
    v_g = g["euros"] + g["btc"] * btc_price
    v_o = p["or_paxg"] * gold_price
    return v_g, v_o


def maybe_rebalance(p: dict, btc_price: float, gold_price: float, fee: float, now: Optional[float] = None) -> Optional[dict]:
    """Vérification mensuelle : rééquilibre si la part de l'or sort de 40-60 %. Renvoie l'opération simulée ou None."""
    now = time.time() if now is None else now
    month = _month(now)
    if p.get("dernier_mois_verifie") == month:
        return None
    p["dernier_mois_verifie"] = month
    v_g, v_o = values(p, btc_price, gold_price)
    total = v_g + v_o
    if total <= 0:
        return None
    share = v_o / total
    if abs(share - GOLD_TARGET) <= BAND:
        return None
    g = p["gardien"]
    move = abs(v_o - total * GOLD_TARGET)  # somme à déplacer (avant frais)
    if share > GOLD_TARGET:  # trop d'or : vendre de l'or, renforcer le gardien
        p["or_paxg"] -= move / gold_price
        eur = move * (1 - fee)
        if g["en_position"]:
            g["btc"] += eur * (1 - fee) / btc_price
            cost = move * fee + eur * fee
        else:
            g["euros"] += eur
            cost = move * fee
        sens = "or → gardien"
    else:  # trop de gardien : alléger le gardien, acheter de l'or
        if g["en_position"]:
            g["btc"] -= move / btc_price
            eur = move * (1 - fee)
        else:
            g["euros"] -= move
            eur = move
        p["or_paxg"] += eur * (1 - fee) / gold_price
        cost = move - eur * (1 - fee)
        sens = "gardien → or"
    p["frais_or_eur"] = p.get("frais_or_eur", 0.0) + cost
    op = {"type": "RÉÉQUILIBRAGE (simulé)", "sens": sens, "le_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime(now)),
          "part_or_avant_pct": round(share * 100, 1), "montant_deplace_eur": round(move, 2), "frais_eur": round(cost, 2),
          "gardien_en_position": g["en_position"]}
    p["reequilibrages"].append(op)
    return op


def summary(p: dict, btc_price: Optional[float], gold_price: Optional[float]) -> dict:
    out = {k: v for k, v in p.items() if k != "gardien"}
    out["gardien"] = gardien_sim.summary(p["gardien"], btc_price)
    if btc_price and gold_price:
        v_g, v_o = values(p, btc_price, gold_price)
        tot = v_g + v_o
        out.update({"valeur_gardien_eur": round(v_g, 2), "valeur_or_eur": round(v_o, 2), "valeur_totale_eur": round(tot, 2),
                    "part_or_pct": round(100 * v_o / tot, 1) if tot else None,
                    "resultat_depuis_debut_pct": round((tot / p["capital_initial_eur"] - 1) * 100, 2)})
    out["prix_paxg_eur"] = round(gold_price, 2) if gold_price else None
    out["or_paxg"] = round(p["or_paxg"], 6)
    out["frais_or_eur"] = round(p.get("frais_or_eur", 0.0), 2)
    return out
