# ORION THUNDER — EXP16 : l'or en journalier avec la méthode du propriétaire

**Rédigé le 13/12/2026, AVANT tout test.** Demande du propriétaire : « Teste l'or en journalier avec ma méthode ».

## Données

- Or : contrat à terme COMEX continu (Yahoo Finance « GC=F »), bougies **journalières**, 30/08/2000 → 11/2026.
  Limite connue : au changement de contrat, petits sauts de prix (≈ 0,5 %) ; sans effet sur la conclusion à cette échelle.
- **Étude 2000-2015** (choix des réglages) · **contrôle 2016 → 11/2026** (jugement).

## La méthode (inchangée, voir `EXP15_CRITERES_LEVIER.md`)

Achat quand Heikin Ashi vert (1 ou 2 bougies) + prix au-dessus de la moyenne mobile (EMA 50/100/200) + MACD (12, 26, 9) au-dessus du signal
+ prix au-dessus du milieu de Bollinger (20 ou 30). Sortie si Heikin Ashi rouge ou MACD sous le signal. Vente à découvert : l'inverse.
Comparaisons : Heikin Ashi seul, MACD seul, Bollinger (retour / cassure), croisement de moyennes, Donchian, et **acheter-garder**.

## Coûts (CFD or type eToro)

- Aller-retour : **0,03 %** (base) / 0,06 % (prudent).
- Frais de nuit : **0,02 % par nuit calendaire** détenue, achat comme vente (base) / 0,04 % (prudent). Un week-end = 3 nuits.
  (≈ 7 % par an si la position est gardée tout le temps : en journalier, c'est un coût important.)

## Critères (TOUS obligatoires, période de contrôle)

1. Rentable net : total > 0 et profit factor ≥ 1,2.
2. Encore positif au coût prudent.
3. Au moins **50 trades** (journalier, un seul marché : seuil abaissé de 200 à 50, déclaré avant).
4. Gain brut moyen par trade ≥ 2 × le coût de l'aller-retour.
5. Plateau : ≥ 60 % des réglages voisins positifs en étude ET en contrôle.
6. Positif au moins 7 années sur 11 (2016-2026).
7. Perte maximale ≤ 25 % à levier 1.
8. Mieux que 99 % de 1 000 stratégies au hasard (même nombre de trades, mêmes durées).
9. **Mieux que acheter-garder en rendement par unité de risque** (rendement annuel / perte maximale) sur le contrôle.

## Levier (seulement pour une stratégie qui passe les 9 critères)

Leviers 1, 2, 5, 10 sur 100 €, coupure automatique à -50 % sur un trade, frais et frais de nuit sur la position entière.
Levier acceptable = le plus grand avec, en étude ET en contrôle : perte maximale ≤ 50 %, aucune coupure, coût prudent positif.
Les résultats avec levier seront de toute façon montrés pour information.
