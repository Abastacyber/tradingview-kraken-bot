# ORION THUNDER — EXP15 : la méthode du propriétaire, avec effet de levier

**Rédigé le 13/12/2026, AVANT tout test.** Ce fichier ne sera plus modifié une fois les tests lancés (ajouts datés seulement).

## Décision du propriétaire (13/12/2026)

> « J'aimerais commencer quand même avec 100 €, même si nous utilisons des leviers » — avec ses indicateurs habituels :
> **MACD, moyenne mobile (MA), Bandes de Bollinger, tendance Heikin Ashi.**

Le levier est accepté **comme décision du propriétaire**, à condition qu'il soit **mesuré avant** (0 €), comme tout le reste.
Rappel de ce que le levier fait : il multiplie le résultat net (gains, pertes, **et frais**). Il ne crée pas d'avantage :
une méthode perdante à levier 1 perd plus vite à levier 10.

## La méthode du propriétaire, traduite en règles (à corriger par le propriétaire si elle ne correspond pas)

**Achat** quand, à la clôture d'une bougie, les 4 sont d'accord :
1. Heikin Ashi : bougie(s) verte(s) (1 ou 2 d'affilée) ;
2. prix au-dessus de la moyenne mobile (EMA 50, 100 ou 200) ;
3. MACD (12, 26, 9) au-dessus de sa ligne de signal ;
4. prix au-dessus du milieu des Bandes de Bollinger (20, 2).

**Sortie** dès que la bougie Heikin Ashi devient rouge **ou** que le MACD repasse sous son signal.
**Vente à découvert** : exactement l'inverse. Testé aussi : chaque indicateur seul (Heikin Ashi, MACD, Bollinger), croisement de moyennes, cassure de Donchian.

## Marchés, coûts, durées

| Groupe | Marchés | Données | Coût aller-retour (base) | Coût de détention |
|---|---|---|---|---|
| Cryptos (Kraken perpétuels) | BTC, ETH, SOL, XRP, DOGE, ADA, LTC, LINK, AVAX, BNB | Binance 1 h, 2020-2026 | 0,14 % | funding réel (BTC/ETH), 0,02 %/jour pour les autres |
| Or (CFD eToro) | XAU/USD | PAXG (Binance) 1 h, jeton adossé à l'or | 0,03 % | frais de nuit 0,02 % par nuit (estimation) |

- Coût prudent = coûts doublés. Le forex sera ajouté dès que des données gratuites seront accessibles (Dukascopy bloqué le 13/12).
- Bougies **1 h et 2 h**. Durée : **(a)** fermeture le soir ; **(b)** position gardée jusqu'au signal de sortie.
- Étude 2020-2023 (choix des réglages) · contrôle 2024 → 11/2026 (jugement).

## Levier simulé : 1, 2, 5, 10

- Position = capital × levier. Les frais et les coûts de détention s'appliquent sur la position entière.
- **Fermeture automatique (règle AMF/ESMA)** : si la perte d'un trade atteint 50 % du capital, la position est coupée (prix le plus défavorable de la bougie).
- « Ruine » = capital sous 10 € (sur 100 €).

## Critères (fixés avant)

**Étape 1 — y a-t-il un avantage ? (levier 1, comme EXP14)** : les 9 critères de `PHASE1_CRITERES.md`, et la même règle,
avec le même réglage, gagnante en contrôle sur **≥ 60 % des cryptos** ; pour l'or (un seul marché) : battre **99 %** des stratégies au hasard.

**Étape 2 — quel levier est supportable ?** (seulement pour une stratégie qui passe l'étape 1)
Levier retenu = le plus grand des leviers testés pour lequel, en étude ET en contrôle : perte maximale ≤ 50 %, **aucune** fermeture automatique,
et résultat au coût prudent toujours positif.

**Si aucune stratégie ne passe l'étape 1 : pas d'argent réel, même à 100 €.** Les résultats avec levier seront montrés pour
illustrer le risque, pas pour décider.
