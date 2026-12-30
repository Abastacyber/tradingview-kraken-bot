# EXP17 — Le forex avec la méthode du propriétaire

**Date : 13/12/2026** · Script : `lab/exp17_forex.py` · Critères fixés AVANT : `docs/thunder/EXP17_CRITERES_FOREX.md`
Paires : EUR/USD, GBP/USD, USD/JPY, AUD/USD (Yahoo Finance). Coûts CFD type eToro : 0,017 à 0,033 % l'aller-retour + 0,01 % par nuit.

## 1. Verdict

**Aucune stratégie ne passe les critères**, ni en journalier (0 / 14), ni en bougies de 1 h (0 / 28). Pas d'argent réel.

## 2. La méthode du propriétaire (levier 1, moyenne des 4 paires, réglage choisi sur l'étude)

| Version | Étude | Contrôle | Trades (contrôle) | Gain brut moyen / trade | Coût / trade | Paires gagnantes |
|---|---|---|---|---|---|---|
| Journalier, achat seul | -6 % (2004-15) | **-19 %** (2016-26) | 723 | **-0,09 %** | 0,02 % | 0 / 4 |
| Journalier, achat + vente | -14 % | **-29 %** | 922 | **-0,12 %** | 0,02 % | 0 / 4 |
| 1 h, achat seul, gardé | -5 % (2024-25) | **-9 %** (2025-26) | 1 351 | 0,00 % | 0,02 % | 0 / 4 |
| 1 h, achat seul, fermé le soir | -7 % | **-9 %** | 1 507 | 0,00 % | 0,02 % | 0 / 4 |

**Différence importante avec les cryptos et l'or :** ici, la méthode perd **avant même les frais** (gain brut négatif en journalier,
nul en 1 h). Le problème ne vient pas du courtier : sur ces 4 paires, les signaux « suivre la tendance » ne marchent pas
(les devises font beaucoup d'allers-retours, peu de tendances durables). Les frais très bas du forex n'y changent rien.

Les autres stratégies : 1 seule variante journalière positive sur 14 (Bollinger retour à la moyenne, +0,4 %, 91 trades, 2 paires sur 4) ; 0 sur 28 en 1 h.

## 3. Le levier sur 100 € (méthode du propriétaire, achat seul, moyenne des 4 paires)

| Levier | Journalier 2004-15 | Journalier 2016-26 | 1 h (07/2025-11/2026) |
|---|---|---|---|
| 1 | 83 € | 81 € | 91 € |
| 2 | 63 € | 65 € | 83 € |
| 5 | 43 € | 32 € | 63 € |
| 10 | 14 € | 6 € | 39 € |
| 20 | 0 € | 0 € | 14 € |

## 4. Ce qu'on apprend

- Forex : coûts très bas, mais **pas de tendance exploitable** par ces indicateurs sur 2004-2026. Plus on met de levier, plus on perd vite.
- Bilan THUNDER (EXP14 à EXP17 : cryptos, or, forex ; 5 min à journalier ; avec et sans levier) : **aucun avantage mesuré**.
  Seul l'or a montré un gain brut, mais inférieur à simplement garder l'or (EXP16).
