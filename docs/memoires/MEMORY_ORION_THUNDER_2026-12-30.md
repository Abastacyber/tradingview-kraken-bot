# MEMORY — ORION THUNDER — 30/12/2026

> Mémoire de séance (sous-projet ORION THUNDER, en pause depuis le 13/12). Aucun secret.
> Précédent : `MEMORY_ORION_THUNDER_2026-12-13.md`.

## Contexte

- Dans la conversation GARDIEN (28-30/12), le propriétaire a proposé de reprendre le day trading manuel de l'or chez eToro avec ses
  indicateurs (MACD, Bollinger, Heikin Ashi, Connors RSI = script AFYH GOLD). Il a choisi de tester d'abord au labo :
  « go pour le test au labo dans THUNDER » (vérifié mot pour mot dans la conversation GARDIEN).
- Demande transmise par la conversation GARDIEN : EXP23 = AFYH GOLD en achat seulement, filtré par la tendance journalière (la piste take-profit du GARDIEN prendra EXP24).

## Fait le 30/12

- Critères écrits et poussés AVANT les tests : `docs/thunder/EXP23_CRITERES_AFYH_ACHAT_TENDANCE.md`.
- **EXP23** (`lab/results/EXP23_afyh_achat_tendance.md`) : **0 / 8 variante validée.** Meilleure (1 h, règle du gardien, objectif 2 R) :
  +10 % en 2024-2026 (contre -72 % en EXP19) mais -34 % en 2020-2023, plateau 0 %. Levier 10 sur 100 € → 19 € au mieux.
  Garder l'or +78 %, gardien journalier sur l'or +68 % sur 2024-2026.
- Vérification sur l'or au comptant Dukascopy : impossible (accès coupé par le fournisseur). Script prêt (`lab/exp23b_verif_dukascopy.py`, `lab/data_dukascopy.py`).
- Aucun argent, aucune clé, rien sur `feature/orion-protocol-v1`.

## Conclusion pour le propriétaire

L'idée « acheter seulement, dans le sens de la tendance » est la bonne : elle fait passer le script de très perdant à proche de zéro.
Mais en intraday, il reste trop peu d'avantage ; c'est la tendance journalière elle-même (garder l'or, ou le gardien) qui paie.
Recommandation : ne pas reprendre le day trading manuel de l'or en réel ; si le propriétaire veut s'entraîner, le faire en compte démo eToro.

## Prochaine action

- Retour à la conversation GARDIEN (or en détention longue, piste take-profit EXP24).
- THUNDER reste en pause.
