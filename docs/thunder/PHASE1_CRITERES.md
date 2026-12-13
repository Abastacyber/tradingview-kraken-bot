# ORION THUNDER — Phase 1 : critères fixés AVANT les tests

**Rédigé le 12/12/2026, avant d'avoir lancé le moindre test.** Ce fichier ne sera plus modifié une fois les tests commencés
(sauf ajout daté en bas, clairement marqué). Objectif : savoir honnêtement si une stratégie intraday est rentable **net de frais**.

## Décisions du propriétaire (12/12/2026)

- Plateforme retenue pour les calculs : **Kraken Derivatives EU** (perpétuels).
- Capital envisagé à terme : **≈ 100 €**.

## Ce que veut dire 100 € (réalisme)

| Gain moyen par jour | Avec 100 €, levier 1 | Avec 100 €, levier 2 |
|---|---|---|
| 0,05 %/jour (déjà excellent) | 0,05 €/jour ≈ 18 €/an | 0,10 €/jour |
| 0,1 %/jour (exceptionnel) | 0,10 €/jour ≈ 37 €/an | 0,20 €/jour |
| 1 %/jour (objectif « 1 €/jour ») | 1 €/jour | — |

**1 €/jour avec 100 € = 1 %/jour = plus de 3 600 %/an en composé : aucun fonds professionnel n'y arrive.**
La phase 1 cherche donc d'abord **un avantage réel et mesuré**, même petit. Avec 100 €, THUNDER sert à prouver que la méthode marche ;
le gain en euros ne pourra grandir qu'avec le capital, et seulement si la preuve est faite.

## Vérifié le 12/12/2026 sur l'API publique Kraken Futures

- PF_XBTUSD : taille minimale 0,0001 BTC (≈ 4,6 $), PF_ETHUSD : 0,001 ETH → compatibles avec 100 €.
- Funding Kraken payé **toutes les heures** ; moyenne sur 12 mois (12/2025 → 12/2026) : **0,0034 % par 8 h** (BTC). Négligeable en intraday.
- Historique Kraken disponible : funding ≈ 1 an ; bougies via l'API (débit limité).

## Données

- **Étude :** BTCUSDT et ETHUSDT, archives Binance (accessibles, plusieurs années), bougies 5 min, 15 min, 1 h.
  Le prix d'un perpétuel suit le prix du marché classique à quelques centièmes de % près.
- **Périodes :** étude 2020-2023 · contrôle 2024 → 11/2026 (comme EXP01-EXP02). Les réglages ne sont choisis que sur l'étude.
- **Vérification finale :** les stratégies retenues sont rejouées sur les bougies Kraken PF_XBTUSD / PF_ETHUSD (dernière année disponible).

## Coûts simulés (par aller-retour, achat + vente)

| Scénario | Coût | Usage |
|---|---|---|
| Base (ordres immédiats) | **0,14 %** (0,05 % × 2 + 0,02 % × 2 de glissement) | critère principal |
| Prudent | **0,28 %** (coûts doublés) | doit rester positif |
| Limit (information seulement) | 0,04 % | ne sert pas à décider |

+ funding réel appliqué pour chaque période de 8 h détenue (achat : on paie si positif ; vente à découvert : on reçoit).

## Stratégies testées (liste fermée)

Les perpétuels permettent **d'acheter ET de vendre à découvert** : chaque stratégie est testée « achat seul » et « achat + vente ».

1. Heikin Ashi (changement de couleur, avec filtre de tendance EMA 200)
2. MACD (croisement 12/26/9)
3. Connors RSI (retour à la moyenne : achat < 10, vente > 90)
4. Bandes de Bollinger (retour à la moyenne 20/2, et cassure)
5. Cassure d'ouverture (plus haut/bas de la 1re heure de la séance de New York ou de Londres)
6. VWAP (prix moyen pondéré par les volumes de la journée : retour vers le VWAP / suivi de tendance au-dessus)
7. Momentum (rendement des N dernières bougies)

Réglages : standards publiés + **grille de réglages voisins** (± autour du standard) pour vérifier qu'il s'agit d'un « plateau » et non d'un coup de chance.
Positions toutes fermées en fin de journée (day trading). Levier 1 dans les calculs.

## Critères de réussite (TOUS obligatoires, sur la période de CONTRÔLE)

1. **Rentable net** au coût de base 0,14 % : rendement total > 0 **et** profit factor ≥ 1,2.
2. **Encore positif** au coût prudent 0,28 %.
3. **Assez de trades** : au moins 200 trades sur la période de contrôle (sinon, pas de conclusion possible).
4. **Gain moyen par trade ≥ 2 fois le coût** (≥ 0,28 % brut), sinon trop fragile.
5. **Robuste** : au moins 60 % des réglages voisins positifs en étude ET en contrôle.
6. **Régulier** : positif au moins 2 années sur 3 de la période de contrôle (2024, 2025, 2026).
7. **Perte maximale (drawdown) ≤ 20 %** à levier 1.
8. **Pas que de la chance** : mieux que 95 % de 1 000 stratégies au hasard ayant le même nombre de trades et la même durée.
9. **Confirmé sur Kraken** (vérification finale) : reste positif au coût de base sur les données PF_XBTUSD / PF_ETHUSD.

**Si aucune stratégie ne remplit tous les critères : on le dit clairement, sans engager un euro.** Pistes ensuite :
horizons plus longs (4 h), forex EUR/USD, ou arrêt de THUNDER.

## Sortie attendue

`lab/exp14_thunder_intraday.py`, rapport `lab/results/EXP14_thunder_intraday.md`, entrée dans `docs/LAB_JOURNAL.md`.
