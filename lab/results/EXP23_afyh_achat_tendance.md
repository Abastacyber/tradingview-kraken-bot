# EXP23 — Script « AFYH GOLD » en ACHAT SEULEMENT, filtré par la tendance journalière de l'or

**30/12/2026** · Script : `lab/exp23_afyh_achat_tendance.py` · Critères avant : `docs/thunder/EXP23_CRITERES_AFYH_ACHAT_TENDANCE.md`
Demande du propriétaire (conversation GARDIEN, 30/12) : « go pour le test au labo dans THUNDER ».
Or = PAXG (Binance), étude 09/2020-2023, contrôle 2024 → 11/2026, coûts d'EXP19 + frais de nuit 0,02 %.

## Verdict : 0 variante sur 8 ne passe les critères

| Bougies | Filtre de tendance | Sortie | 2020-2023 | 2024-2026 | Trades (2024-26) | Gagnants | Gain brut / trade | Plateau | Levier 10 (100 € → 2024-26) |
|---|---|---|---|---|---|---|---|---|---|
| 15 min | prix > EMA200 | TP 2R ou stop | -81 % | -81 % | 3 457 | 43 % | -0,01 % | 0 % | 0 € |
| 15 min | règle du gardien | TP 2R ou stop | -76 % | -72 % | 2 938 | 44 % | -0,01 % | 0 % | 0 € |
| **1 h** | prix > EMA200 | TP 2R ou stop | -39 % | **+4 %** | 837 | 47 % | +0,05 % | 0 % | 8 € |
| **1 h** | **règle du gardien** | **TP 2R ou stop** | **-34 %** | **+10 %** | 717 | 48 % | +0,06 % | 0 % | **19 €** |
| 1 h | prix > EMA200 | suiveur seul | -48 % | -15 % | 749 | 46 % | +0,02 % | 0 % | 1 € |
| 1 h | règle du gardien | suiveur seul | -42 % | -12 % | 637 | 47 % | +0,03 % | 0 % | 3 € |

Comparaisons (mêmes périodes) : **acheter et garder l'or** +3 % (2020-23) / **+78 %** (2024-26) — en CFD avec frais de nuit -19 % / +44 % ;
**gardien journalier appliqué à l'or** -9 % (perte max -18 %) / **+68 %** (perte max -22 %).

## Lecture

- **L'hypothèse se vérifie en partie** : en 1 h, « achat seulement + tendance » transforme le script (EXP19 : -72 % en 2024-2026)
  en résultat légèrement positif (+4 % à +10 %). Ne plus vendre à découvert et suivre la tendance de fond est la bonne direction.
- **Mais ce n'est pas un avantage solide** : la même règle perd -34 % à -39 % en 2020-2023, aucun réglage voisin n'est positif sur les deux
  périodes (plateau 0 %), le profit factor reste sous 1,2 et le gain brut par trade (0,05 %) dépasse à peine le coût (0,035 % + nuits).
- En 15 min, tout reste fortement perdant.
- **Levier 10 sur 100 €** (minimum eToro de 1 000 $) : 100 € deviennent 8 à 19 € sur 2024-2026, la meilleure période.
- Pendant ce temps, **garder l'or** (+78 %) ou le **gardien journalier sur l'or** (+68 %) ont fait 7 à 20 fois mieux, avec moins d'efforts et de risque.
- **Vérification sur l'or au comptant (Dukascopy XAU/USD) : non faite** — le fournisseur coupe l'accès après une seule requête depuis
  l'environnement (30/12, comme le 13/12). Script prêt : `lab/exp23b_verif_dukascopy.py` + `lab/data_dukascopy.py`.
