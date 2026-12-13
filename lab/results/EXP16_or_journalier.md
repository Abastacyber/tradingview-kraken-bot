# EXP16 — L'or en journalier avec la méthode du propriétaire

**Date : 13/12/2026** · Script : `lab/exp16_or_journalier.py` · Critères fixés AVANT : `docs/thunder/EXP16_CRITERES_OR_JOURNALIER.md`
Données : or COMEX continu (Yahoo GC=F), journalier, 30/08/2000 → 30/11/2026 (6 588 jours). Étude 2000-2015, contrôle 2016-2026.
Coûts CFD (type eToro) : 0,03 % l'aller-retour + 0,02 % par nuit (week-end = 3 nuits).

## 1. Verdict

**Aucune stratégie ne passe les 9 critères** (0 sur 14 : 7 familles × achat seul / achat + vente). Pas d'argent réel.

## 2. La méthode du propriétaire (levier 1, meilleur réglage choisi sur 2000-2015)

| Version | 2000-2015 | 2016-2026 | Perte max (2016-26) | Trades (2016-26) | Durée moyenne |
|---|---|---|---|---|---|
| Achat seul (EMA 200, HA 1 bougie, Bollinger 30) | +8 % | **-2 %** | -29 % | 188 | 4 jours |
| Achat + vente (EMA 200, HA 2 bougies) | -20 % | **-9 %** | -32 % | 211 | 4 jours |
| *Achat seul, SANS frais de nuit (information)* | *+48 %* | *+24 %* | *-22 %* | | |
| **Acheter et garder l'or** (sans frais de nuit) | **+287 %** | **+245 %** | -44 % / -34 % | 1 | — |
| Acheter et garder **en CFD** (avec frais de nuit) | +26 % | +55 % | | | |

Lecture :
- Les signaux de la méthode ont un **petit avantage avant frais de nuit** (+24 % à +48 %), mais :
  1. ils restent **10 fois moins rentables que simplement garder l'or** (+245 % à +287 %) — la méthode sort trop souvent d'une tendance de fond très forte ;
  2. **les frais de nuit des CFD (≈ 7 % par an) mangent l'avantage** : -2 % sur 2016-2026.
- Même l'acheter-garder perd l'essentiel de sa performance en CFD (+245 % → +55 %) : **les CFD sont faits pour des positions courtes,
  pas pour garder de l'or des mois.**

## 3. Autres stratégies (contrôle 2016-2026, levier 1)

Meilleures en achat seul : croisement EMA 30/200 +18 % (11 trades seulement), Bollinger cassure +14 % (22 trades), Donchian 20 +14 % (44 trades),
Bollinger retour +11 % (31 trades). Toutes : trop peu de trades, réglages voisins instables, ou résultat négatif avec coûts prudents.
Toutes les versions « achat + vente » perdent (l'or monte sur le long terme : vendre à découvert va contre la tendance).

## 4. Le levier sur 100 € (méthode du propriétaire, achat seul)

| Levier | 2000-2015 : 100 € → | Perte max | 2016-2026 : 100 € → | Perte max |
|---|---|---|---|---|
| 1 | 108 € | -25 % | 98 € | -29 % |
| 2 | 101 € | -47 % | 87 € | -52 % |
| 5 | 33 € | -90 % | 29 € | -89 % |
| 10 | **0 €** | -100 % | **0 €** | -100 % |

Le levier multiplie aussi les frais de nuit (calculés sur toute la position) : à levier 10, ≈ 70 % du capital par an partent en frais de nuit.

## 5. Ce qu'on apprend

1. En journalier, l'or a surtout été une **tendance de fond haussière** (2000-2026 : ×13). Ce qui a payé, c'est **de rester investi**,
   pas d'entrer et sortir.
2. Pour garder de l'or longtemps, un CFD est le mauvais outil (frais de nuit). Les supports « réels » (jeton PAXG ou or physique / ETC) n'ont pas ces frais.
   Ce serait de l'investissement de long terme (logique GARDIEN), pas THUNDER.
3. Bilan THUNDER après EXP14, EXP15, EXP16 : **aucun avantage mesuré** en day trading, en 1-2 h, ni en journalier sur l'or, avec ou sans levier.
