# EXP22 — Données de la blockchain (Coin Metrics) pour le GARDIEN

**13/12/2026** · Script : `lab/exp22_blockchain_gardien.py` · Critère avant : `docs/thunder/EXP22_CRITERES_BLOCKCHAIN_GARDIEN.md`

## Verdict : les 4 filtres REJETÉS

Part des 16 réglages où le gardien + filtre fait mieux (rendement ÷ perte max) que le gardien seul, en étude ET en contrôle (seuil : plus de 50 %) :

| Filtre | BTC/EUR 2020-2026 (test principal) | BTC/USD 2013-2026 (vérification longue) |
|---|---|---|
| F1 veto euphorie (pas d'achat si MVRV > 2,75) | 19 % | 12 % |
| F2 achat en capitulation (MVRV < 1) | 12 % | 0 % |
| F3 mineurs sains (Hash Ribbons) | 12 % | 44 % |
| F4 accumulation (bitcoins qui quittent les plateformes) | 0 % | 0 % |

Réglage 20/50 (rendement annuel, perte max) — BTC/EUR 2024-2026 : gardien +24,7 %/an, -34 % ; F3 +20,5 %/an, -35 % ; F4 +24,8 %/an, -29 %.
Vérification longue 2020-2026 : F2 +50 %/an au lieu de +39 % (acheter en capitulation paie), mais perte max -74 % au lieu de -62 % en 2013-2019.

## Lecture

- Le gardien attend déjà la confirmation de la tendance (prix > EMA200) : la plupart des signaux de la blockchain arrivent **au même moment**
  ou n'ajoutent rien (F1 ne change presque rien : le MVRV dépasse rarement 2,75 quand le gardien voudrait acheter).
- **F2 (acheter quand MVRV < 1)** est la seule idée qui rapporte plus sur la longue période — mais elle achète **avant** la confirmation,
  donc subit des baisses plus profondes : c'est de l'anticipation, contraire à la logique « réagir, pas prévoir » du projet.
- **F4** retarde les achats et fait rater des débuts de tendance.
- Note : au 12/12/2026, le MVRV du BTC est à **0,93** (< 1, zone historique de capitulation : 2015, fin 2018, 03/2020, 2022). Ce n'est pas un signal
  d'achat du gardien (qui attend la tendance), mais c'est une information de contexte.
