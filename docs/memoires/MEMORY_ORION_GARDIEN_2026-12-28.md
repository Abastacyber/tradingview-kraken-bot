# MEMORY — ORION GARDIEN — 28/12/2026

## État
- **Bot réel** : en ligne sur Render, **EN EUROS** (enveloppe 20 € intacte). Aucun ordre depuis la sortie du 06/11.
- **Marché** : BTC/EUR ≈ 46 000 € (clôture 27/12 : 46 050 €). Tendance baissière : EMA20 ≈ 45 400 € < EMA50 ≈ 50 700 € ; EMA200 ≈ 60 300 €.
  Un achat demanderait de remonter au-dessus de ≈ 60 400 € (+31 %). Le prix est repassé au-dessus de l'EMA20 : petit mieux, pas un signal.
- **Or** : PAXG/EUR ≈ 3 338 € chez Kraken (28/12).

## Ce qui a été fait aujourd'hui
1. Veille du 27/12 récupérée → `docs/veille/VEILLE_2026-12-27.md` (aucune veille du 20/12 enregistrée).
2. **Décision du propriétaire : rééquilibrer l'or seulement quand l'écart dépasse 10 points** (part de l'or hors de 40-60 %, vérifié une fois par mois).
3. **Panier SIMULÉ « gardien + or 50/50 » ajouté au bot** (aucun ordre réel) :
   - `gardien_or.py` : démarrage 50 € gardien + 50 € PAXG ; rééquilibrage mensuel si l'écart dépasse 10 points ;
     si le gardien est en euros, ce sont ses euros qui bougent ; s'il est en BTC, on vend ou achète une partie des BTC ; frais 0,40 % par ordre.
   - Partie gardien : mêmes règles que le gardien réel (EMA20/50 + EMA200, stop 12 ATR).
   - Page **`/gardien/or`** et bloc « panier_gardien_or_50_50 » dans **`/gardien/comparaison`**.
   - Notification téléphone « 🪙 » à chaque rééquilibrage simulé. Une panne de ce panier ne touche jamais le gardien réel.
   - 8 tests ajoutés ; **113 tests PASS**.

## Décisions
- Variante C (13/12) + rééquilibrage « écart > 10 points » (28/12) : en **simulation** d'abord, comme la variante rapide.
- Le réel avec l'or demandera : un GO du propriétaire, une enveloppe d'au moins 50-100 € (minimum Kraken PAXG ≈ 4 €),
  une fonction de « versement » et les ordres PAXG à coder (Effort « Élevé »).

## À faire par le propriétaire
1. ⚠️ **Avant le 01/01/2027 : ouvrir l'appli Kraken** (pas un lien reçu par e-mail) et regarder s'il y a un formulaire de
   **résidence fiscale** (règle européenne DAC8). S'il y en a un, le remplir. Sinon, rien à faire. Sans réponse, Kraken pourrait bloquer le compte, donc le bot.
2. Vérifier dans l'appli Kraken que **PAXG s'achète en euros** (règles MiCA).
3. Dire le montant envisagé si le panier or passe un jour en réel.

## Prochaine action (Claude)
- Vérifier que le panier or démarre bien sur Render (page `/gardien/or`) et suivre la comparaison des trois portefeuilles simulés.
- Récupérer la veille du 03/01/2027 à la prochaine séance.
- Piste de laboratoire en attente : EXP23 (take-profit sur le gardien, jamais testé).

## Complément du 30/12/2026
- Idée du propriétaire : refaire du day trading manuel de l'or chez eToro avec ses indicateurs (script AFYH GOLD : MACD, Bollinger, Heikin Ashi, Connors RSI).
- Rappel des résultats déjà mesurés :
  - EXP19 : le script est rejeté.
  - Relevé eToro : les achats ont gagné, les ventes à découvert ont tout reperdu, et les signaux n'ont aucun avantage avant frais.
  - Avis donné : pas d'argent réel.
- **GO pour un test au labo dans THUNDER** : le même script en **achat seul**, seulement quand l'or est en tendance haussière journalière.
  Consigne envoyée à la conversation THUNDER (EXP23 proposé). La piste take-profit du gardien devient **EXP24**.
- Le bot réel n'a pas été modifié. À suivre dans la conversation THUNDER.
