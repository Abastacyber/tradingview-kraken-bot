# EXP18 — L'or en détention longue pour le GARDIEN (laboratoire uniquement)

**Date : 13/12/2026** · Script : `lab/exp18_or_gardien.py` · Critère fixé AVANT : `docs/thunder/EXP18_CRITERES_OR_GARDIEN.md`
Étude faite depuis la conversation THUNDER. **Aucun changement du bot réel** : la décision appartient à la conversation GARDIEN + GO du propriétaire.

## 1. L'or seul, en euros, 2004 → 11/2026

| Mesure | Valeur |
|---|---|
| Multiplié par | **×10** (≈ +10,6 % par an) |
| Perte maximale | **-37 %** |
| Pire baisse | ≈ **6 ans 1/2 sous l'ancien sommet** (2012-2019) |
| Périodes de 3 ans gagnantes | 86 % |
| Années négatives | 3 sur 22 (pire : -31 %, 2013) |
| Corrélation avec le BTC (2020-2026) | **0,08** (quasiment indépendants) |

## 2. L'or aide-t-il le gardien ? (2020-2026, réglage 20/50 affiché, verdict sur les 16 réglages)

| Portefeuille | 2020-2023 rendement | perte max | Calmar | 2024-2026 rendement | perte max | Calmar | Réglages qui battent A |
|---|---|---|---|---|---|---|---|
| A. Gardien BTC seul (actuel) | +52,8 %/an | -36,9 % | 1,43 | +24,7 %/an | -33,9 % | 0,73 | — |
| B. 50 % gardien + 50 % or gardé | +35,7 %/an | -28,7 % | 1,25 | +24,2 %/an | -26,6 % | 0,91 | 0 % ❌ |
| C. idem, rééquilibré chaque année | +31,9 %/an | **-20,2 %** | 1,58 | +24,8 %/an | **-16,4 %** | **1,52** | 56 % (seuil 60 %) |
| **D. Gardien + « parking » en or** | **+59,7 %/an** | -36,4 % | **1,64** | **+33,4 %/an** | -29,7 % | 1,13 | **88 % ✅** |

(Calmar = rendement annuel ÷ perte maximale : plus c'est haut, mieux c'est.)

- **D remplit le critère fixé avant** : quand le gardien est en euros (BTC en baisse), placer ces euros en or a rapporté plus
  **et** n'a pas augmenté la pire perte, sur 14 réglages sur 16. Environ 69 conversions en 7 ans (0,40 % chacune).
- **C** (moitié gardien, moitié or, rééquilibré une fois par an) **divise la perte maximale par 2** (-16 % au lieu de -34 % en 2024-2026)
  pour le même rendement, mais échoue de peu au critère (56 % des réglages au lieu de 60 %).
- **E** (la règle du gardien appliquée à l'or) : 0 % des réglages font mieux que garder l'or (2004-2015 et 2016-2026). L'or se garde, il ne se « trade » pas.

## 3. Le test de résistance (à lire avant de décider)

2020-2026 a été une **très bonne période pour l'or** (+22 % par an en 2024-2026). On a rejoué D avec les mouvements de l'or de sa
**pire période** (à partir du sommet de 09/2011) à la place des vrais : **D fait alors moins bien que A sur 100 % des réglages**
(perte max -41 % au lieu de -37 %).
→ Le « parking en or » remplace un placement **sans risque** (les euros) par un placement **qui peut perdre 30 à 40 %**
et rester 6 ans sous l'eau. Il a gagné ici parce que l'or a monté, pas grâce à une mécanique garantie.

## 4. Questions pratiques

| Support | Coût | Avantage | Point d'attention |
|---|---|---|---|
| **PAXG chez Kraken** (jeton adossé à 1 once d'or) | 0,40 % (limit) par achat / vente ; écart ≈ 0,03 % ; pas de frais de nuit | même plateforme que le gardien, automatisable | **Statut MiCA incertain** : plusieurs sources signalent l'absence d'autorisation européenne du jeton (échéance citée : 30/10/2026). PAXG/EUR s'échange encore chez Kraken le 13/12/2026 (≈ 75 000 € par jour) — **à vérifier** dans l'appli Kraken. Fiscalité : crypto-actif (31,4 % à la conversion en euros). |
| **ETC or physique** (ex. Xtrackers IE Physical Gold ≈ 0,11 %/an, Amundi Physical Gold ≈ 0,12 %/an) | frais de courtage + ≈ 0,12 % par an | or physique en coffre, réglementé | compte-titres (pas de PEA, pas d'assurance-vie selon les sources), **pas automatisable avec le bot** ; flat tax 31,4 % |
| CFD or (eToro) | frais de nuit ≈ 7 %/an | — | **à éviter** pour une détention longue (EXP16) |

## 5. Conclusion pour le GARDIEN

- **Candidat sérieux, pas encore une recommandation de mise en œuvre** : la variante D passe le critère, la variante C réduit fortement le risque.
  Les deux reposent sur 7 ans seulement, dont une période exceptionnelle pour l'or, et le test de résistance est défavorable à D.
- Avant toute mise en œuvre (conversation GARDIEN, GO du propriétaire) : vérifier le statut de PAXG chez Kraken (MiCA), choisir entre
  **D** (plus de rendement, risque or ajouté quand le gardien est « en sécurité ») et **C** (moins de pertes, plus simple), et décider de la part.
