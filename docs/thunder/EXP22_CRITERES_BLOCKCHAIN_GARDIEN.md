# EXP22 — Données de la blockchain pour le GARDIEN (BTC)

**Rédigé le 13/12/2026, AVANT tout test.** GO du propriétaire : « Lance le test des données de la blockchain pour le GARDIEN ».
Laboratoire uniquement (aucun changement du bot réel). Source : Coin Metrics, API communautaire gratuite (accès ajouté le 13/12).

## Données (journalières, BTC)

- **MVRV** (CapMVRVCur) : valeur de marché ÷ « valeur réalisée » (prix moyen auquel chaque bitcoin a bougé pour la dernière fois).
  > 1 : les détenteurs sont en moyenne en gain ; < 1 : en perte (zones historiques de capitulation : 2015, fin 2018, 03/2020, 2022, 12/2026).
- **Puissance de calcul** (HashRate) → « Hash Ribbons » : moyenne 30 jours vs 60 jours (sous 60 = mineurs en difficulté).
- **Bitcoins sur les plateformes** (SplyExNtv) : s'ils diminuent, les détenteurs retirent (accumulation).

## Variantes (le gardien actuel + un filtre ; seuils fixés sur l'étude ou niveaux standards)

- **F1 Veto euphorie** : pas de nouvel achat si MVRV > son 90e centile de l'étude (2020-2023).
- **F2 Achat en capitulation** : en plus du gardien, acheter quand MVRV < 1 et rester acheteur tant que MVRV < 1 (sortie ensuite par les règles du gardien) ; stop 12 ATR conservé.
- **F3 Mineurs sains** : achat du gardien seulement si moyenne 30 j de la puissance de calcul > moyenne 60 j.
- **F4 Accumulation** : achat du gardien seulement si les bitcoins sur les plateformes ont baissé sur 30 jours.

Gardien = réglages réels (EMA rapide > lente et prix > EMA200, sortie EMA, stop suiveur 12 ATR, limit 0,40 %, stop 0,80 % + 0,5 %).

## Critère (même logique qu'EXP04a / EXP11)

**Test principal** : BTC/EUR journalier 2020-2023 (étude) / 2024 → 11/2026 (contrôle). Une variante est **acceptée** si elle améliore
le rapport rendement annuel ÷ |perte max| du gardien seul en étude **ET** en contrôle pour **plus de la moitié des 16 réglages**.
**Vérification longue (information)** : BTC/USD Coin Metrics 2013-2019 / 2020-2026 (prix de clôture seulement, stop approché).
