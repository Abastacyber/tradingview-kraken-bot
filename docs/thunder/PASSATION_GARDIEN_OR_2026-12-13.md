# Passation THUNDER → GARDIEN : l'or en détention longue

**13/12/2026.** Décision du propriétaire (conversation THUNDER) : « On passe à l'or en détention longue pour le GARDIEN ».
La mise en œuvre touche le bot réel → elle se fait **dans la conversation GARDIEN**, sur `feature/orion-protocol-v1`,
avec effort « Élevé » et GO du propriétaire à chaque étape d'argent réel (règles de `CLAUDE.md`).
Rien n'a été modifié sur le bot réel depuis THUNDER.

## Ce qui est déjà établi (branche `orion-thunder`)

- **EXP18** (`lab/results/EXP18_or_gardien.md`, script `lab/exp18_or_gardien.py`, critère avant `docs/thunder/EXP18_CRITERES_OR_GARDIEN.md`) :
  - or en euros 2004-2026 : ×10, +10,6 %/an, perte max -37 %, 6,5 ans sous l'eau (2012-2019), corrélation BTC 0,08 ;
  - **D « parking en or »** (euros du gardien placés en or quand il est vendeur) : bat le gardien seul sur **88 %** des 16 réglages (critère ✅) ;
    2024-26 : +33 %/an, perte max -30 % (gardien seul : +25 %/an, -34 %) ; **mais** test de résistance « or en baisse type 2011 » : moins bon sur 100 % des réglages ;
  - **C 50 % gardien + 50 % or, rééquilibré chaque année** : même rendement, **perte max divisée par 2** (-16 % au lieu de -34 %), 56 % des réglages (critère ❌ de peu) ;
  - la règle du gardien appliquée à l'or : jamais meilleure que garder l'or.
- **EXP16** : un CFD (frais de nuit ≈ 7 %/an) est le mauvais support pour garder de l'or. **EXP19 / relevé eToro** : les gains réels du propriétaire
  sur l'or venaient du côté acheteur pendant la hausse.

## Support envisagé : PAXG chez Kraken (vérifié le 13/12 via l'API publique)

- Paire **PAXG/EUR** : statut `online`, minimum **0,0012 PAXG ≈ 4,1 €**, écart ≈ 0,03 %, ≈ 75 000 € échangés par jour ; historique journalier Kraken depuis 12/2024.
- Frais spot Kraken : 0,40 % (limit) / 0,80 % (immédiat). Pas de frais de nuit.
- ⚠️ **Statut MiCA du jeton incertain** (sources : absence de passeport « ART », échéance citée 30/10/2026). Le propriétaire doit vérifier
  dans l'appli Kraken qu'il peut acheter du PAXG avec des euros. Risque émetteur (Paxos) et fiscalité crypto (31,4 % à la conversion en euros).

## Décisions à prendre avec le propriétaire (conversation GARDIEN)

1. **Variante** : C (50/50 rééquilibré : moins de pertes, plus simple) ou D (parking : plus de rendement, mais l'argent « à l'abri » prend le risque de l'or),
   ou une part plus petite (ex. 30 % d'or).
2. **Support** : PAXG chez Kraken (automatisable) après vérification MiCA, ou ETC or physique hors bot (≈ 0,12 %/an, compte-titres).
3. **Montant** (lié au « versement » en attente côté GARDIEN).

## Étapes proposées (une à la fois, tests avant chaque envoi)

1. Laboratoire GARDIEN : refaire EXP18 avec la variante choisie, frais 0,40/0,80 %, glissement PAXG, minimum 4 € ; vérifier sur l'historique Kraken PAXG/EUR (12/2024 →).
2. **Simulation en parallèle** dans le bot (comme la variante EMA10/30) : portefeuille fictif + page de comparaison, aucun ordre réel, plusieurs semaines.
3. Puis seulement, GO du propriétaire pour du réel (petit montant), avec réconciliation Kraken et notifications.
