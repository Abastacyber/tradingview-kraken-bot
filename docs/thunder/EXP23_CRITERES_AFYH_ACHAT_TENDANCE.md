# EXP23 — Script « AFYH GOLD » en ACHAT SEULEMENT, quand l'or est en tendance haussière journalière

**Rédigé le 30/12/2026, AVANT tout test.** Demande du propriétaire (conversation GARDIEN, 30/12, mot pour mot) :
« go pour le test au labo dans THUNDER ». Contexte : il envisage de reprendre le day trading manuel de l'or chez eToro avec
ses indicateurs. Seule piste jamais testée : achat seulement + filtre de tendance (EXP19 testait achat ET vente, sans filtre).
Laboratoire uniquement ; aucun argent, aucune clé eToro, branche `orion-thunder`.

## Hypothèse

Le script AFYH GOLD devient rentable s'il n'est utilisé **qu'à l'achat** et **seulement quand l'or est en tendance haussière journalière**.

## Règles

- **Briques inchangées** (copiées d'EXP19 / script « Dernier script gold ») : MACD 12/26/9 (croisement), Connors RSI 3/2/100 qui croise 50,
  clôture au-dessus de la bande de Bollinger 20/2, Heikin Ashi vert ; signal si **2 briques sur 4** ; pause d'1 bougie.
  Stop initial 1,5 ATR(14) ; objectif 2 R (variante a) ou pas d'objectif (variante b) ; point mort à +1 R puis suiveur 1 ATR.
- **Achat seulement** : les signaux de vente sont ignorés (aucune vente à découvert, aucun retournement).
- **Filtre de tendance**, calculé sur le **dernier jour clôturé** (aucune vue sur le futur), appliqué à l'entrée seulement :
  - **T1 (principal)** : clôture journalière > EMA200 journalière ;
  - **T2 (secondaire)** : règle du gardien appliquée à l'or (EMA20 > EMA50 ET clôture > EMA200, journalier).
- Bougies **15 min et 1 h**. Or = PAXG (Binance), heures du week-end retirées. Étude 09/2020-2023, contrôle 2024 → 11/2026.
- Si Dukascopy (XAU/USD au comptant) répond : même test en vérification ; sinon, dit clairement.

## Coûts (identiques à EXP19 + frais de nuit d'EXP16)

0,0225 % d'écart (mesuré sur le relevé eToro) + 0,01 % de glissement par aller-retour ; **0,02 % par nuit** si la position passe 21 h UTC.
Prudent = tout doublé.

## Critères (THUNDER, inchangés — EXP19)

Sur le contrôle, levier 1, réglages du script (2 sur 4, stop 1,5 ATR, suiveur 1 ATR) : profit factor ≥ 1,2 et total > 0 ;
positif au coût prudent ; ≥ 200 trades ; gain brut moyen ≥ 2 × coût ; positif 2 années sur 3 ; perte max ≤ 20 % ;
mieux que 99 % de stratégies au hasard (mêmes durées, **achat seulement** pendant les mêmes jours de tendance) ;
plateau : ≥ 60 % des 27 réglages voisins (1/2/3 briques × stop 1/1,5/2 ATR × suiveur 0,5/1/1,5 ATR) positifs en étude ET contrôle.

## Comparaisons (information)

Acheter et garder l'or (avec et sans frais de nuit) ; gardien journalier appliqué à l'or ; levier 10 sur 100 €
(minimum eToro de 1 000 $ d'exposition), coupure automatique à -50 %.
