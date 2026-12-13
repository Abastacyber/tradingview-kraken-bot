# EXP20 — « Gardien baissier » sur perpétuels (Kraken Derivatives EU)

**Rédigé le 13/12/2026, AVANT tout test.** GO du propriétaire : « Oui, lance le test du gardien baissier sur perpétuels ».
Reprise d'EXP07 (rejeté le 30/11 : coût de marge Kraken classique ≈ 22 %/an sur BTC, 44 %/an sur ETH) avec les coûts des perpétuels.
Laboratoire uniquement, aucun ordre, aucun changement du bot réel.

## Règles (identiques à EXP07, seuls les coûts du côté vendeur changent)

- **Côté acheteur = le gardien actuel** (achat au comptant chez Kraken) : EMA rapide > lente ET prix > EMA200 ; sortie si rapide < lente ;
  stop suiveur 12 ATR ; ordres limit 0,40 % ; stop = 0,80 % + 0,5 % de glissement.
- **Côté vendeur = perpétuel** : vente à découvert si EMA rapide < lente ET prix < EMA200 ; rachat si rapide > lente ;
  stop suiveur 12 ATR (plus bas depuis l'entrée + 12 ATR). **Levier 1** (position = capital).
- Coûts vendeur (base) : frais maker **0,02 %** à l'entrée et à la sortie sur signal ; stop = taker 0,05 % + 0,5 % de glissement ;
  **funding réellement reçu ou payé** chaque jour (archives Binance BTCUSDT / ETHUSDT : en moyenne le vendeur reçoit).
- Scénario prudent : frais vendeur doublés **et funding Kraken = moitié de celui de Binance** (Kraken a été ≈ 2 fois plus bas sur 12 mois).
- Scénario sévère : funding **ignoré** (zéro reçu) et frais doublés.
- Données BTC/EUR et ETH/EUR journalières (comme EXP07) ; étude 2020-2023, contrôle 2024 → 11/2026 ; 16 réglages (10/15/20/30 × 40/50/75/100).

## Critère (identique à EXP07)

Ajouter le côté vendeur améliore le rapport **rendement ÷ |perte maximale|** du gardien seul, sur l'étude **ET** le contrôle,
pour la **majorité des 16 réglages**, sur **BTC ET ETH**, au coût de base. Résultat affiché aussi aux scénarios prudent et sévère.
Sinon : rejeté.

Limites connues : le perpétuel Kraken est en dollars (petit effet de change ignoré) ; il faut transférer l'argent entre le compte
au comptant et le compte « futures » ; risque de liquidation très faible à levier 1 avec un stop à 12 ATR, mais non nul.
