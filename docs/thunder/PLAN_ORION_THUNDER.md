# ORION THUNDER — plan du projet

> **EN PAUSE depuis le 13/12/2026** (décision du propriétaire). Bilan : EXP14-EXP20 et relevé eToro, aucun avantage mesuré. Suite : GARDIEN (or en détention longue, `PASSATION_GARDIEN_OR_2026-12-13.md`).

**Créé le 11/12/2026** · Sous-projet d'ORION, décidé et nommé par le propriétaire.
Branche GitHub : `orion-thunder` (jamais déployée sur Render, ne touche jamais au bot réel ORION GARDIEN).

## L'objectif du propriétaire (ses mots, résumés)

- Un bot **plus dynamique** que le gardien (2-3 trades/an) : **day trading, voire scalping**, une ou plusieurs positions par jour.
- **Gagner un peu chaque jour** (ordre de grandeur évoqué : 1 à 2 € par jour), puis faire grossir le capital.
- **Savoir AVANT si c'est rentable** : ne pas attendre des mois pour le découvrir.
- Ouvert à **changer de plateforme** (Kraken ou autre) et de **marché** (BTC, autres cryptos, devises…).
- Indicateurs qu'il aime : MACD, Connors RSI, Bandes de Bollinger, **Heikin Ashi** (utilisé pour l'or chez eToro et au début du bot).

## Ce qu'on sait déjà (preuves du laboratoire ORION)

- **Le blocage n°1 est le coût, pas la durée des trades.** Kraken achat-vente classique : 0,40 % (limit) / 0,80 % (immédiat) par ordre.
  EXP01 : en 15 min, le gain moyen brut par trade (0,01 à 0,1 %) est 10 à 80 fois plus petit que le coût → perdant par construction.
- Le scalping de 2025 : environ 57 % de trades gagnants avant frais, mais -0,9 % par trade après frais. Pas de preuve de rentabilité.
- **Contrats à terme (futures/perpétuels)** : Kraken Pro affichait le 20/11/2026 **0,02 % maker / 0,05 % taker** au palier 1,
  soit 15 à 40 fois moins que l'achat-vente classique (+ frais de financement à intégrer). Accès depuis la France : **vérifié le 11/12/2026** (Kraken Derivatives EU, CySEC/MiFID ; levier ≤ 10 imposé par l'AMF depuis le 19/11/2026).
- Le levier ne crée aucun avantage : il agrandit gains ET pertes (krach du 03/12/2026 : 2 à 4 Md$ de positions liquidées).
- Réalisme : 1-2 €/jour = 5-10 %/jour avec 20 € (impossible), ≈ 0,05-0,1 %/jour avec 2 000 € (très ambitieux).
  Études : la grande majorité des day traders particuliers perdent (Brésil 2019 : 97 %) ; il faut un avantage MESURÉ.

## Les phases

| Phase | Contenu | Argent |
|---|---|---|
| **0. Vérifier** ✅ 11/12 (`PHASE0_PLATEFORMES_2026-12-11.md`) | Plateformes à frais bas accessibles à un particulier en France : Kraken Futures (UE), autres (Binance, Bitget…), courtiers forex régulés. Frais exacts, financement, levier max, minimums, API, fiscalité FR. | 0 € |
| **1. Laboratoire** ❌ 12/12 : aucun avantage (EXP14) | Stratégies intraday (5 min, 15 min, 1 h) sur BTC/ETH perpétuels : indicateurs du propriétaire + stratégies classiques (cassure d'ouverture, VWAP, momentum, retour à la moyenne). Coûts réels de la plateforme retenue. **Critères fixés avant les tests.** Réponse « rentable ou pas » en quelques jours. | 0 € |
| **2. Simulation en direct** | Seulement si la phase 1 trouve un avantage robuste : simulation sur données en direct ; avec beaucoup de trades, 2 à 4 semaines suffisent statistiquement. | 0 € |
| **3. Micro-réel** | Petit capital, levier 1 à 2 maximum, perte maximale par jour plafonnée, arrêt automatique. | décision du propriétaire |

**Si la phase 1 ne trouve aucun avantage : on le dit clairement, sans engager un euro**, et on explore une autre piste (forex, autre marché) ou on s'arrête.

## Règles propres à THUNDER

- Mêmes règles de sécurité qu'ORION (aucun secret écrit, une modification à la fois, tester, raisonner net de frais, ne rien inventer).
- Aucun argent réel, aucune clé API de plateforme de dérivés sans décision explicite du propriétaire.
- Ne jamais pousser sur `feature/orion-protocol-v1` ; ne jamais modifier le bot réel ORION GARDIEN.
- À chaque fin de conversation : `docs/memoires/MEMORY_ORION_THUNDER_AAAA-MM-JJ.md` (daté), envoyé au propriétaire et poussé sur `orion-thunder`.

## Bilan au 13/12/2026

EXP14 (day trading BTC/ETH), EXP15 (méthode du propriétaire 1-2 h, 10 cryptos + or, levier), EXP16 (or journalier), EXP17 (forex journalier et 1 h) : **aucun avantage mesuré**. Aucun argent engagé.

## Questions ouvertes pour le propriétaire

- ~~Capital envisagé~~ → **≈ 100 €** (12/12/2026). Plateforme : **Kraken Derivatives EU** (12/12/2026).
- Critères de la phase 1 : `docs/thunder/PHASE1_CRITERES.md` (à valider).
- Forex EUR/USD en comparaison : oui / non ?
