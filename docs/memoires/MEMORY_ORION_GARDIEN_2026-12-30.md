# MEMORY — ORION GARDIEN — 30/12/2026

## État
- **Bot réel** : en ligne, **EN EUROS** (enveloppe 20 € intacte). Aucun signal d'achat : le BTC est à ≈ 46 000 €, le seuil d'achat à ≈ 60 400 €.
- **Simulations en parallèle** (aucun ordre réel) :
  - le gardien (100 €) ;
  - la variante rapide EMA10/30 ;
  - le panier « gardien + or 50/50 », en ligne depuis le 28/12. Il se rééquilibre si l'écart dépasse 10 points. Page `/gardien/or`.

## Ce qui a été fait
- **Idée du propriétaire** : refaire du day trading manuel de l'or chez eToro avec ses indicateurs
  (script AFYH GOLD : MACD, Bollinger, Heikin Ashi, Connors RSI).
- **Rappel des résultats déjà mesurés** :
  - EXP19 : le script est rejoué et rejeté (−72 % à −99,9 %).
  - Relevé eToro réel :
    - 429 trades sur l'or, −119 $ et −75 $ de frais de nuit ;
    - les **achats** ont gagné +377 $, les **ventes à découvert** ont perdu −496 $ ;
    - les signaux n'ont aucun avantage avant frais.
- **Avis donné** : pas d'argent réel sur cette méthode.
- **GO du propriétaire pour un test au labo dans THUNDER** : le même script en **achat seul**, seulement quand l'or est en tendance
  haussière journalière (clôture > EMA200 ; variante secondaire : règle du gardien appliquée à l'or). Critères fixés avant les tests.
  Consigne envoyée à la conversation THUNDER (EXP23 proposé).

## Décisions
- Numérotation : EXP23 = ce test THUNDER ; la piste « take-profit » du gardien devient **EXP24**.
- Aucune modification du bot réel.

## À faire par le propriétaire
1. ⚠️ **Avant le 01/01/2027** : formulaire de résidence fiscale (DAC8), à chercher dans l'appli Kraken, s'il y en a un.
2. Vérifier que le PAXG s'achète en euros dans l'appli Kraken.
3. Suivre le test de l'or dans la conversation **THUNDER**.

## Prochaine action (Claude GARDIEN)
- Récupérer le résumé du test THUNDER et la veille du 03/01/2027.
- Vérifier le démarrage du panier or sur `/gardien/or`, et le rééquilibrage du 1er janvier : en principe aucun, puisque l'écart est d'environ 0.

## Résultat du test THUNDER (EXP23, reçu le 30/12)
- **Rejeté** : 0 variante sur 8 ne passe les critères fixés avant le test.
- **Meilleure variante** (bougies 1 h, règle du gardien, objectif 2R) : +10 % en 2024-2026, mais −34 % en 2020-2023.
  Aucun réglage voisin n'est solide : ce n'est pas un vrai avantage.
- En 15 min : −72 % à −86 %. À levier 10 (minimum eToro) : 100 € deviennent 8 à 19 €.
- Sur 2024-2026 : **garder l'or +78 %**, **gardien journalier sur l'or +68 %** (perte max −22 %). Cela conforte le panier or du gardien (variante C).
- Recommandation : pas de day trading manuel de l'or en réel ; pour s'entraîner, le **compte démo eToro**.

## Organisation des projets (30/12, en soirée)
- **THUNDER → THUNDER GOLD** :
  - nouvelle conversation « Projet ORION — THUNDER GOLD » sur la branche `thunder-gold` ;
  - l'ancienne conversation THUNDER est archivée (réversible) ; son historique reste sur `orion-thunder`.
- **Journal du compte démo eToro** : `docs/thunder_gold/JOURNAL_DEMO_ETORO_OR.xlsx`.
  - Trois feuilles : Mode d'emploi, Journal, Bilan.
  - Règles écrites avant : achat seul, tendance journalière, bougies 1 h, stop 1,5 ATR, objectif 2R, 100 $ × levier 10.
  - Point d'étape après 50 trades et 2 mois, avec des critères fixés à l'avance.
- **Base des projets** : `docs/BASE_PROJETS.md` (AEGIS, ORION GARDIEN, ORION THUNDER GOLD, MENHIR), avec les liens entre projets et le registre des leçons.
- **MENHIR** = uniquement le compte-titres et le PEA sur Trade Republic. Conversation à ouvrir. Rien trouvé d'antérieur (Drive, dépôt, conversations).
- **Nouvelle règle** (dans `CLAUDE.md`) : conversation compactée ou qui perd en qualité → passation et nouvelle conversation.
  Cette conversation GARDIEN a déjà été compactée une fois : son remplacement est proposé au propriétaire.
