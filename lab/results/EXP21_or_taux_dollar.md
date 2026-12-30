# EXP21 — Taux réels et dollar comme filtre pour l'or

**13/12/2026** · Script : `lab/exp21_or_taux_dollar.py` · Critère avant : `docs/thunder/EXP21_CRITERES_OR_TAUX_DOLLAR.md`
Données Yahoo : or (GC=F ÷ EUR/USD), fonds TIP (taux réels, approximation), indice dollar DXY ; 12/2003 → 11/2026.

## Verdict : REJETÉ — les 4 variantes

| | 2004-2015 | | 2016-2026 | | Réglages meilleurs que garder |
|---|---|---|---|---|---|
| **Or gardé (référence)** | **+9,2 %/an** | perte max -37 % | **+11,7 %/an** | perte max -29 % | — |
| F1 taux réels en baisse (N = 252) | +9,0 %/an | -26 % | +7,6 %/an | -27 % | 0 / 4 |
| F2 dollar en baisse (N = 126) | +2,8 %/an | -28 % | +3,1 %/an | -26 % | 0 / 4 |
| F3 au moins un des deux (N = 252) | +8,1 %/an | -33 % | +9,5 %/an | **-23 %** | 1 / 4 (seul) |
| F4 les deux (N = 126) | +2,9 %/an | -25 % | +0,2 %/an | -37 % | 0 / 4 |

## Lecture

- Sortir de l'or quand les taux réels montent ou que le dollar se renforce **coûte plus de rendement que cela n'évite de pertes**.
  Les filtres sur 1 à 3 mois sont nettement perdants (trop de changements, 130 à 270 conversions à 0,40 %).
- Seul le réglage long (12 mois, F1 ou F3) s'approche de l'or gardé, avec une perte max un peu plus faible — isolé, non robuste.
- Contexte connu : depuis 2022, l'or a monté **malgré** la hausse des taux réels (achats massifs des banques centrales) — la relation
  historique taux réels / or s'est en partie cassée.
- **Leçon : pour l'or, garder reste mieux que filtrer avec les taux et le dollar.** Cela renforce la variante C (or gardé, rééquilibré) côté GARDIEN.
