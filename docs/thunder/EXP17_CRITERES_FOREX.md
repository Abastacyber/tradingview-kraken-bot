# ORION THUNDER — EXP17 : le forex avec la méthode du propriétaire

**Rédigé le 13/12/2026, AVANT tout test.** Demande du propriétaire : « Teste le forex avec ma méthode ».

## Marchés et données (Yahoo Finance)

- **EUR/USD, GBP/USD, USD/JPY, AUD/USD** (liste fixée dans `PHASE1B_PLAN_ET_CRITERES.md`).
- **A. Journalier** : 12/2003 → 11/2026 (AUD/USD depuis 05/2006). Étude 2004-2015 · contrôle 2016 → 11/2026. **Test principal.**
- **B. Bougies 1 h** : 02/2024 → 11/2026 seulement (Yahoo ne donne que 2 ans d'historique horaire).
  Étude 03/2024 → 06/2025 · contrôle 07/2025 → 11/2026. **Test indicatif** (période courte) : il ne peut pas suffire seul à valider.

## Méthode et comparaisons

Méthode du propriétaire identique à EXP15/EXP16 (Heikin Ashi + EMA + MACD + milieu de Bollinger ; sortie si Heikin Ashi change ou MACD se retourne),
achat seul et achat + vente. Comparaisons : Heikin Ashi seul, MACD seul, Bollinger retour / cassure, croisement de moyennes, Donchian.
En 1 h : (a) fermeture le soir à 20 h UTC (avant les frais de nuit) ; (b) position gardée jusqu'au signal.

## Coûts (CFD forex type eToro, estimations)

| Paire | Écart moyen retenu | Coût par ordre (demi-écart + glissement 0,005 %) | Aller-retour |
|---|---|---|---|
| EUR/USD | 1 pip ≈ 0,009 % | 0,010 % | 0,020 % |
| GBP/USD | 2 pips ≈ 0,015 % | 0,0125 % | 0,025 % |
| USD/JPY | 1 pip ≈ 0,007 % | 0,0085 % | 0,017 % |
| AUD/USD | 1,5 pip ≈ 0,023 % | 0,0165 % | 0,033 % |

Frais de nuit : **0,01 % par nuit calendaire**, achat comme vente (≈ 3,6 % par an). Coût prudent = tout doublé.

## Critères (TOUS obligatoires, période de contrôle, journalier)

Jugement en **portefeuille** (moyenne des 4 paires, même règle et même réglage partout ; réglage choisi sur l'étude) :
1. Rentable net : total > 0 et profit factor ≥ 1,2.
2. Encore positif au coût prudent.
3. Au moins **100 trades** au total sur les 4 paires.
4. Gain brut moyen par trade ≥ 2 × le coût moyen de l'aller-retour.
5. Plateau : ≥ 60 % des réglages voisins positifs en étude ET en contrôle.
6. Positif au moins 7 années sur 11.
7. Perte maximale du portefeuille ≤ 25 % à levier 1.
8. Mieux que 95 % de stratégies au hasard (même nombre de trades, mêmes durées).
10. Gagnant sur **au moins 3 paires sur 4**.

Bougies 1 h : mêmes critères (100 trades, années remplacées par « positif sur les 2 moitiés du contrôle »), à titre indicatif.

## Levier

Le forex bouge peu : le levier est l'usage courant (plafond légal 30 sur les grandes paires). Leviers testés : 1, 2, 5, 10, 20 (journalier).
Pour une stratégie qui passe : levier acceptable = le plus grand avec perte max ≤ 50 %, aucune coupure, coût prudent positif, en étude ET en contrôle.
Résultats de la méthode du propriétaire avec levier montrés dans tous les cas, pour information.
