"""
EXPÉRIENCE 11 — Positions COT des gestionnaires d'actifs comme outil de PRUDENCE (réglages du gardien réel).

EXP04b (20/11) : réduire la mise quand les gestionnaires d'actifs (fonds) réduisent leur position nette sur les contrats
bitcoin/ether du CME diminuait toujours la perte max, mais coûtait du rendement. On refait le test avec les réglages
réels (entrée « état », sortie EMA, stop 12 ATR, ordres limit 0,40 %) et une méthode plus exigeante.

Signal COT : position nette des gestionnaires d'actifs (rapport CFTC du mardi, utilisé à partir du samedi suivant
= 4 jours après, jamais avant sa publication). « Réduction » = position nette plus basse qu'il y a N semaines.

Variantes fixées AVANT (N = 4, 8 et 13 semaines, pour vérifier que le résultat ne tient pas à un seul réglage) :
  - VETO   : pas d'achat tant que les fonds réduisent (on attend qu'ils arrêtent de réduire).
  - DOSAGE : achat à 50 % de l'enveloppe si les fonds réduisent le jour de l'achat, sinon 100 %.
  Le dosage est aussi comparé à un « témoin » investissant toujours sa part moyenne (miser moins réduit mécaniquement le risque).

Critère : meilleur Calmar (rendement annuel ÷ |perte max|) que le gardien seul (et que le témoin pour le dosage),
étude ET contrôle, majorité des 16 réglages, BTC ET ETH, pour au moins 2 des 3 durées N. Sinon : rejeté.
Données ETH COT : depuis avril 2021 seulement (étude ETH plus courte).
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
import data_alt as ALT  # noqa: E402
import exp08_taille_volatilite as V  # noqa: E402
import exp09_indicateurs_aegis as X  # noqa: E402

IS, OOS = ("2020-01-01", "2023-12-31"), ("2024-01-01", "2100-01-01")
GRID = list(itertools.product((10, 15, 20, 30), (40, 50, 75, 100)))
WEEKS = (4, 8, 13)


def main():
    rows = []
    for asset, sym in (("BTC", "BTCEUR"), ("ETH", "ETHEUR")):
        d = data.load("1d", start=(2020, 1), sym=sym)
        cot = ALT.cot_asset_managers(asset).reindex(d.index, method="ffill")
        for n in WEEKS:
            reducing = (cot < cot.shift(7 * n)).fillna(False)
            frac_dose = pd.Series(np.where(reducing, 0.5, 1.0), index=d.index)
            for pname, (a, b) in (("étude", IS), ("contrôle", OOS)):
                base, veto, dose, tem = [], [], [], []
                for fast, slow in GRID:
                    beq, _ = X.simulate(d, fast, slow)
                    base.append(V.calmar(beq.loc[a:b]))
                    veq, _ = X.simulate(d, fast, slow, extra=~reducing)
                    veto.append(V.calmar(veq.loc[a:b]))
                    deq, used = V.simulate(d, fast, slow, frac_dose)
                    dose.append(V.calmar(deq.loc[a:b]))
                    avg = float(np.mean(used)) if used else 1.0
                    teq, _ = V.simulate(d, fast, slow, pd.Series(avg, index=d.index))
                    tem.append(V.calmar(teq.loc[a:b]))
                B, Vt, D, T = (np.array(x, dtype=float) for x in (base, veto, dose, tem))
                rows.append({"marché": asset, "N semaines": n, "période": pname,
                             "gardien seul : rendement %/an · perte max": f"{np.median(B[:, 0]):.1f} · {np.median(B[:, 1]):.1f}",
                             "VETO : rendement · perte max": f"{np.median(Vt[:, 0]):.1f} · {np.median(Vt[:, 1]):.1f}",
                             "VETO % réglages > gardien": int(round(100 * np.mean(Vt[:, 2] > B[:, 2]))),
                             "DOSAGE : rendement · perte max": f"{np.median(D[:, 0]):.1f} · {np.median(D[:, 1]):.1f}",
                             "DOSAGE % réglages > gardien": int(round(100 * np.mean(D[:, 2] > B[:, 2]))),
                             "DOSAGE % réglages > témoin": int(round(100 * np.mean(D[:, 2] > T[:, 2])))})
    res_dir = os.path.join(HERE, "results"); os.makedirs(res_dir, exist_ok=True)
    out = [f"# EXPÉRIENCE 11 — Positions COT comme outil de prudence ({date.today().isoformat()})", "",
           "Réglages du gardien réel ; 16 réglages EMA voisins ; médianes. Étude 2020-2023 (ETH : COT depuis 04/2021), contrôle 2024-2026.", "",
           V.md(pd.DataFrame(rows)), ""]
    path = os.path.join(res_dir, "EXP11_cot_prudence.md")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print(path)


if __name__ == "__main__":
    main()
