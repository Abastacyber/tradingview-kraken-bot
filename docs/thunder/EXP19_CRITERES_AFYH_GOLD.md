# EXP19 — Le script du propriétaire « AFYH GOLD » rejoué sur l'historique de l'or

**Rédigé le 13/12/2026, AVANT tout test.** Source des règles : Google Drive du propriétaire, document « Dernier script gold »
(indicateur Pine « AFYH GOLD - Signaux manuels (MACD/CRSI/BB + HA, SL/TP/Units) », modifié le 11/11/2025).
Contexte : relevé eToro du propriétaire (05/2021 → 12/2026) analysé le 13/12 — 429 trades manuels sur l'or, levier 20.

## Règles (copiées du script, rien d'inventé)

- Briques : MACD(12,26,9) croisement ligne/signal · Connors RSI(3,2,100) croise 50 · clôture hors de la bande de Bollinger(20, 2) · couleur Heikin Ashi.
- Signal d'achat (de vente) si **au moins 2 briques sur 4** sont haussières (baissières), à la clôture ; pause d'1 bougie entre deux signaux identiques ;
  si achat et vente en même temps, le score le plus fort l'emporte.
- Stop initial = **1,5 × ATR(14)** ; R = cette distance. Objectif TP2 = **2 R** (TP1 = 1 R sert au passage au point mort).
- À +1 R (clôture) : stop au prix d'entrée ; ensuite stop suiveur à **1 × ATR** sous la clôture (au-dessus pour une vente).
- Un nouveau signal opposé retourne la position (comme le tableau du script) ; un signal identique ne fait rien si la position est ouverte.

Deux variantes de sortie (le script trace TP2 mais les trades réels montrent surtout des sorties au stop suiveur) :
**(a) sortie à TP2 ou au stop** ; **(b) pas d'objectif, sortie au stop (point mort puis suiveur) uniquement**.

## Données, coûts

- Or : PAXG (Binance), bougies **15 min et 1 h**, 09/2020 → 11/2026, heures du week-end retirées. Étude 09/2020-2023, contrôle 2024 → 11/2026.
- Coût par aller-retour : **0,0225 % de l'exposition** (écart réel moyen mesuré sur le relevé eToro du propriétaire) + 0,01 % de glissement → ≈ 0,035 %.
- Frais de nuit : 0,02 % par nuit (achat comme vente). Coût prudent = doublé.
- Exécution prudente : si une bougie touche le stop ET l'objectif, on compte le stop.

## Critères (identiques à EXP15 pour l'or seul)

À levier 1, sur le contrôle : rentable (profit factor ≥ 1,2), positif au coût prudent, ≥ 200 trades, gain brut ≥ 2 × coût,
positif sur 2 années sur 3, perte max ≤ 20 %, meilleur que 99 % de stratégies au hasard ; plateau : on fait varier
minSignals (1, 2, 3), stop (1,0 / 1,5 / 2,0 ATR) et suiveur (0,5 / 1,0 / 1,5 ATR) → ≥ 60 % des réglages voisins positifs en étude ET en contrôle.
Puis levier 20 (celui du propriétaire) sur 100 €, coupure automatique à -50 %.
