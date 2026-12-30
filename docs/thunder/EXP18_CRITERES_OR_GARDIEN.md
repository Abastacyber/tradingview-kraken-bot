# EXP18 — L'or en détention longue pour le GARDIEN (étude seulement)

**Rédigé le 13/12/2026, AVANT tout test.** Demande du propriétaire : « Étudie l'or en détention longue pour le GARDIEN ».
Étude faite depuis la conversation THUNDER, **dans le laboratoire uniquement** : aucun changement du bot réel.
Toute mise en œuvre se décidera dans la conversation GARDIEN, avec le GO du propriétaire.

## Questions

1. **L'or seul, en euros, sur le long terme** (2004 → 11/2026) : rendement, perte maximale, durée de la pire baisse,
   part des périodes de 3 ans gagnantes. Information, pas de critère.
2. **L'or aide-t-il le GARDIEN ?** Période 2020-2026 (étude 2020-2023, contrôle 2024 → 11/2026), comme EXP05/EXP10 :
   - **A. Référence** : gardien BTC seul (réglages réels : EMA rapide > lente et prix > EMA200, sortie EMA, stop suiveur 12 ATR, limit 0,40 %).
   - **B. 50 % gardien BTC + 50 % or acheté et gardé**, sans rééquilibrage.
   - **C. Idem avec rééquilibrage annuel** (0,40 % de frais sur la part échangée).
   - **D. « Parking en or »** : le gardien BTC, mais quand il est en euros, l'argent est placé en or (et revendu pour racheter du BTC).
     Frais 0,40 % à chaque conversion.
   - **E. Pour information** : la règle du gardien appliquée à l'or (EXP04b avait conclu : pas robuste).

## Données et coûts

- Or en euros = or COMEX (Yahoo GC=F) ÷ EUR/USD (Yahoo), journalier ; week-ends : dernier prix connu.
- BTC/EUR journalier (archives Binance, comme les expériences du gardien).
- Or acheté via un support **sans frais de nuit** (jeton PAXG chez Kraken : 0,40 % limit à l'achat et à la vente ;
  ou ETC or physique : ≈ 0,12 % par an). Simulation : 0,40 % par conversion + 0,12 % par an de frais de garde (prudence).

## Critère (fixé avant, même logique qu'EXP05 / EXP10)

Une variante B, C ou D est **recommandable** si, pour **au moins 60 % des 16 réglages** du gardien (EMA rapide 10/15/20/30 × lente 40/50/75/100) :
- son **Calmar** (rendement annuel ÷ perte maximale) est **meilleur que A** en étude **ET** en contrôle ;
- et sa perte maximale en contrôle n'est **pas pire** que celle de A.
