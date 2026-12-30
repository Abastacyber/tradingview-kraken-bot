# EXP20 — « Gardien baissier » sur perpétuels (EXP07 refait avec les coûts Kraken Derivatives EU)

**13/12/2026** · Script : `lab/exp20_gardien_baissier_perp.py` · Critère avant : `docs/thunder/EXP20_CRITERES_GARDIEN_BAISSIER_PERP.md`

## Verdict : REJETÉ — 0 % des 16 réglages améliorés, sur BTC et ETH, dans les 3 scénarios de coûts

| Médianes des 16 réglages (coût de base) | Gardien seul | Gardien + vendeur sur perpétuel |
|---|---|---|
| BTC 2020-2023 | **+451 %**, perte max -39 % | +371 %, perte max **-55 %** |
| BTC 2024-2026 | **+66 %**, perte max -34 % | +63 %, perte max **-53 %** |
| ETH 2020-2023 | **+1 066 %**, perte max -50 % | +488 %, perte max **-70 %** |
| ETH 2024-2026 | +43 %, perte max -44 % | **+167 %**, perte max -49 % |

Année par année (BTC, réglage 20/50) : 2021 +83 % → +33 % · **2022 -7 % → +47 %** · 2023 +39 % → **-19 %** · 2024 +81 % → +32 % ·
2025 -3 % → +12 % · 2026 +8 % → +29 %.

## Lecture

- Les perpétuels règlent bien le problème des coûts d'EXP07 : BTC 2024-2026 passe de +9 % (marge classique) à **+63 %**, le funding reçu aide.
- Mais le vrai problème reste : **les rebonds violents** des marchés baissiers (2021, 2023, début 2024) déclenchent des pertes, et la
  **perte maximale s'aggrave nettement** (-53 % au lieu de -34 % sur BTC). Le côté vendeur gagne les années de baisse (2022, 2025, 2026)
  mais rend davantage les années de reprise.
- ETH 2024-2026 est le seul cas favorable (+167 %), mais la même règle fait deux fois moins bien en 2020-2023 : pas robuste.
- **Conclusion confirmée (EXP07, EXP20) :** pendant les baisses, le gardien doit rester **en euros** (ou, à l'étude côté GARDIEN, en or : EXP18).
