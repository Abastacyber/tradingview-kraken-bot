# EXP15 — Méthode du propriétaire (Heikin Ashi + MA + MACD + Bollinger) et levier, 10 cryptos + or

**Date : 13/12/2026** · Script : `lab/exp15_levier_proprio.py` · Critères fixés AVANT : `docs/thunder/EXP15_CRITERES_LEVIER.md`
Données : Binance 1 h (2020 → 11/2026) ; or = PAXG (jeton adossé à l'or, heures du week-end retirées). Forex : pas de données (Dukascopy bloqué).

## 1. Verdict

**Aucune stratégie ne passe l'étape 1** (avantage réel à levier 1) — ni la méthode du propriétaire, ni les autres, ni sur les cryptos, ni sur l'or.
→ Selon la règle fixée avant les tests : **pas d'argent réel, même 100 €, même avec levier.**

7 familles × réglages voisins × achat seul / achat + vente × fermeture le soir / position gardée × 1 h / 2 h × 11 marchés.
112 sélections (réglage choisi sur 2020-2023) : 0 passe C1-C6 + C10.

## 2. La méthode du propriétaire, en chiffres (levier 1)

| Marché | Bougies | Mode | 2020-2023 (étude) | 2024-2026 (contrôle) | Gain brut / trade | Coût / trade |
|---|---|---|---|---|---|---|
| 10 cryptos (moyenne) | 1 h | achat | -61 % | **-70 %** | 0,04 % | 0,17 % |
| 10 cryptos | 2 h | achat | +78 % | **-2 %** | 0,16 % | 0,17 % |
| 10 cryptos | 2 h | achat + vente | -74 % | **-58 %** | 0,09 % | 0,17 % |
| Or | 1 h | achat | -53 % | +4 % | 0,04 % | 0,03 % |
| Or | 2 h | achat | -7 % | **+43 %** | 0,13 % | 0,03 % |
| Or | 2 h | achat + vente | -21 % | **+54 %** | 0,10 % | 0,03 % |

- **Cryptos :** les frais Kraken (0,17 % en moyenne avec l'écart des petites cryptos) mangent tout le gain brut. Les bougies de 2 h
  sont nettement moins mauvaises que celles de 1 h (le gain brut par trade est 3 à 4 fois plus grand), mais restent juste sous zéro.
- **Or :** c'est le **seul marché où le gain brut dépasse nettement le coût** (frais CFD très bas). En 2024-2026 la méthode gagne
  +43 % à +54 %… **mais l'or a monté de +78 % sur la même période** (acheter et garder) : la méthode suit la hausse sans faire mieux.
  En 2020-2023 (or quasi stable, +3 %), **la même méthode perdait** (-7 % à -21 %). Ce n'est donc pas une preuve d'avantage.

## 3. Le levier sur 100 €

Capital de départ 100 €, frais sur la position entière, coupure automatique à -50 % (règle AMF/ESMA).

**Cryptos, méthode du propriétaire, 2 h, achat, contrôle 2024-2026 (moyenne des 10) :**

| Levier | 100 € deviennent | Pire crypto | Perte maximale moyenne | Cryptos ruinées (< 10 €) |
|---|---|---|---|---|
| 1 | 98 € | 37 € | -49 % | 0 / 10 |
| 2 | 94 € | 11 € | -75 % | 0 / 10 |
| 5 | 20 € | 0 € | -97 % | 7 / 10 |
| 10 | 0 € | 0 € | -100 % | 10 / 10 |

En 1 h, c'est pire : à levier 2, 6 à 10 cryptos sur 10 sont ruinées.

**Or, méthode du propriétaire, 2 h, achat — les deux périodes :**

| Levier | 2020-2023 (or stable) | Perte max | 2024-2026 (or +78 %) | Perte max |
|---|---|---|---|---|
| 1 | 93 € | -16 % | 143 € | -9 % |
| 2 | 84 € | -30 % | 199 € | -16 % |
| 5 | 56 € | -62 % | 240 € | -53 % |
| 10 | **19 €** | **-89 %** | 625 € | -63 % |

Le levier 10 transforme 100 € en 625 € **seulement** pendant une forte hausse de l'or, et en 19 € pendant une période calme,
avec à chaque fois des chutes de 60 à 90 % en cours de route. Le levier ne crée pas d'avantage : il amplifie la tendance du marché
et les frais. Achat + vente à levier 10 en 2020-2023 : 100 € → 2 €.

## 4. Ce qu'on apprend

1. **Cryptos en 1-2 h chez Kraken : non rentable**, même avec les frais des perpétuels (confirme EXP14).
2. **L'or chez un courtier à frais bas est le seul cas où le coût n'écrase pas tout** (gain brut 3 à 4 fois le coût en 2 h).
   Mais aucune méthode testée ne bat le simple « acheter et garder » de l'or, et toutes ont perdu en 2020-2023.
3. **Le levier sur 100 €** : à 5-10, le risque de ruine est très élevé sur les cryptos et sur l'or dès que le marché n'est plus en forte tendance.
4. Les bougies plus longues aident toujours : 2 h > 1 h. Le seul résultat solide du laboratoire reste le suivi de tendance en journalier (EXP02).
