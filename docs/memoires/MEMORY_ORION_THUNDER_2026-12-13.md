# MEMORY — ORION THUNDER — 13/12/2026

> Mémoire de fin de conversation (sous-projet ORION THUNDER). Aucun secret.
> Précédent : `MEMORY_ORION_THUNDER_2026-12-12.md` (EXP14 : day trading 5 min – 1 h non rentable).

## État au 13/12/2026

- Le propriétaire veut : positions sur bougies **1 h – 2 h** (le day trading est la limite, pas plus rapide), **changer de courtier si besoin**,
  tester **les devises (forex)** et **d'autres cryptos**, garder l'or en piste.
- **Plan + critères de la phase 1 bis rédigés AVANT les tests** : `docs/thunder/PHASE1B_PLAN_ET_CRITERES.md` (à valider).
  15 marchés (10 cryptos Kraken, 4 devises, or), bougies 1 h / 2 h, fermeture le soir OU position gardée jusqu'au signal,
  9 familles d'EXP14 + EMA + Donchian, critères d'EXP14 + protection contre la chance (règle gagnante sur ≥ 60 % des marchés du groupe).
- **Premier tri des courtiers** : IG (API REST, EUR/USD ≈ 0,6 pip, or ≈ 0,3 $) = meilleur candidat pour forex/or ;
  eToro (connu du propriétaire) à vérifier ; Interactive Brokers inadapté à 100 € (2 $ minimum par ordre) ; XTB exclu (API fermée 14/03/2025).
  Or chez un courtier CFD : coût ≈ 10-20× plus bas que chez Kraken → ratio mouvement/coût potentiellement bien meilleur (à mesurer).
- Accès réseau `datafeed.dukascopy.com` ajouté (accepté par le propriétaire) : 1 téléchargement réussi puis limitation d'accès (429 / coupures) → à réessayer lentement.
- 0 € engagé, aucun compte, aucune clé. Rien touché sur `feature/orion-protocol-v1`.

## Suite (13/12) — analyse des frais avec 100 € et eToro

Rapport : `docs/thunder/ANALYSE_FRAIS_100EUR_2026-12-13.md`.
- **eToro a désormais une API publique** (ouvrir/fermer des positions, démo et réel, clés créées sur le site web dans
  Réglages → Trading → API Key Management, compte vérifié). Un bot entièrement automatique chez eToro est donc techniquement possible
  (ce n'était pas le cas lors du premier projet). Éligibilité France à confirmer par le propriétaire (sans créer de clé).
- **Mais avec 100 €** : eToro impose ≈ 1 000 $ d'exposition minimum sur l'or et les devises → levier ≈ 10 (contraire à la règle levier 1-2) ;
  crypto chez eToro ≈ 2 % l'aller-retour (exclu). IG : contrat forex minimum ≈ 2 500-5 000 €. IBKR : 2 $ minimum par ordre.
  → **Seul Kraken perpétuels permet de trader à levier 1 avec 100 €.** Forex / or à levier 1 = ≈ 1 000 € chez eToro.
- Proposition : EXP15 en deux volets (Kraken 10 cryptos = jouable avec 100 € ; forex + or aux coûts eToro = « est-ce que ça vaudrait le coup plus tard »).

## Suite (13/12) — EXP15 : méthode du propriétaire avec levier

- Le propriétaire veut commencer avec 100 € **même avec levier**, avec ses indicateurs (MACD, MA, Bollinger, Heikin Ashi).
  Décision notée ; le levier est d'abord mesuré (0 €). Critères fixés avant : `docs/thunder/EXP15_CRITERES_LEVIER.md`.
- **EXP15** (`lab/results/EXP15_levier_proprio.md`) : **aucune stratégie ne passe l'étape 1** (cryptos ni or).
  Méthode du propriétaire : cryptos -70 % (1 h) à -2 % (2 h) ; or +43/+54 % en 2024-26 mais or +78 % en acheter-garder et pertes en 2020-23.
  Levier : cryptos ruinées à 5-10 ; or levier 10 = 625 € (2024-26) ou 19 € (2020-23).
- Forex non testé : Dukascopy bloqué (limitation d'accès) → autre source à trouver.
- Conformément à la règle : **pas d'argent réel**.

## Suite (13/12) — EXP16 : or en journalier, méthode du propriétaire

- Accès `query1.finance.yahoo.com` ajouté (accepté par le propriétaire) : or COMEX journalier 2000 → 2026.
- **EXP16** (`lab/results/EXP16_or_journalier.md`) : **0 / 14 stratégie passe les critères.** Méthode du propriétaire achat seul : -2 % sur 2016-2026
  (frais CFD inclus), +24 % sans frais de nuit, contre +245 % en acheter-garder. Levier 5 → 29 € ; levier 10 → 0 €.
- **Bilan THUNDER (EXP14-16) : aucun avantage mesuré**, ni en day trading, ni en 1-2 h, ni en journalier sur l'or, avec ou sans levier.

## Suite (13/12) — EXP17 : forex, méthode du propriétaire

- **EXP17** (`lab/results/EXP17_forex.md`) : 4 paires, journalier 2004-2026 + 1 h 2024-2026. **0 stratégie validée.**
  Méthode du propriétaire : -19 % (journalier achat, 2016-26), -29 % (achat + vente), -9 % (1 h) ; gain brut négatif ou nul **avant** frais.
- **Bilan THUNDER EXP14-17** (cryptos, or, forex ; 5 min → journalier ; avec/sans levier) : **aucun avantage mesuré. 0 € engagé.**

## Suite (13/12) — EXP18 : l'or en détention longue pour le GARDIEN (étude seulement)

- Demande du propriétaire : étudier l'or en détention longue pour le GARDIEN. Fait **dans le laboratoire, branche orion-thunder** ;
  aucun changement du bot réel ; à reprendre dans la conversation GARDIEN.
- **EXP18** (`lab/results/EXP18_or_gardien.md`) : variante **D « parking en or »** (les euros du gardien placés en or quand il est vendeur)
  bat le gardien seul sur 88 % des réglages (critère ✅) ; variante **C** (50/50 rééquilibré chaque année) divise la perte max par 2 mais 56 % (critère ❌ de peu).
  Test de résistance (or en baisse comme après 2011) : D moins bon sur 100 % des réglages. PAXG chez Kraken : statut MiCA à vérifier.

## Suite (13/12) — relevé eToro du propriétaire + script AFYH GOLD (EXP19)

- Le propriétaire a fourni son relevé eToro (5 copies identiques, gardées hors du dépôt). Analyse agrégée :
  `docs/thunder/ANALYSE_ETORO_ET_AFYH_GOLD_2026-12-13.md`. 429 trades or à levier 20 : 61 % gagnants, PF 0,94, -119 $ (+ -75 $ de nuit) ;
  **achats +377 $, ventes -496 $**. Compte : -497 $ de résultat + -83 $ de frais de nuit.
- Script retrouvé sur le Drive : « Dernier script gold » (AFYH GOLD : MACD, Connors RSI, Bollinger, Heikin Ashi, 2 sur 4, stop 1,5 ATR, 130 $ × 20).
  **EXP19** : rejoué sur l'or 2020-2026 → -72 % à -100 %, 0 réglage voisin positif.

## Suite (13/12) — décision : l'or en détention longue pour le GARDIEN

- Le propriétaire choisit de passer à **l'or en détention longue pour le GARDIEN**. Mise en œuvre = bot réel → **conversation GARDIEN**.
- Passation écrite : `docs/thunder/PASSATION_GARDIEN_OR_2026-12-13.md` (résultats EXP18, PAXG/EUR chez Kraken vérifié : online, minimum ≈ 4,1 €,
  MiCA incertain ; décisions C ou D, support, montant ; étapes labo → simulation parallèle → réel avec GO). Message envoyé à la session GARDIEN.
- THUNDER : bilan EXP14-17, 19 = aucun avantage mesuré ; THUNDER en pause de fait.

## Suite (13/12) — autocritique + EXP20 : gardien baissier sur perpétuels

- Autocritique faite avec le propriétaire : 61 % de trades gagnants sur eToro mais PF 0,94 (perte moyenne 1,7× le gain moyen) → non rentable ;
  scalping Kraken 2025 : 57 % gagnants mais -0,9 %/trade après frais. Changer de plateforme ou augmenter le capital ne règle pas l'absence d'avantage.
- **EXP20** (`lab/results/EXP20_gardien_baissier_perp.md`) : gardien + côté vendeur sur perpétuel, levier 1 → **REJETÉ** (0 % des réglages) ;
  les perpétuels règlent les coûts (BTC contrôle +63 % au lieu de +9 % en EXP07) mais la perte max s'aggrave (-53 % au lieu de -34 %).
- Seule piste restante : l'or en détention longue côté GARDIEN (passation faite). THUNDER en pause.

## DÉCISION FINALE DU 13/12/2026

**Le propriétaire met ORION THUNDER EN PAUSE et passe au GARDIEN.**
Bilan : EXP14 à EXP20 + relevé eToro → aucune stratégie rapide rentable net de frais ; vente à découvert rejetée ; levier rejeté.
Pour relancer THUNDER un jour : nouvelle idée précise, critères fixés avant, même méthode (laboratoire, 0 €).

## Suite (13/12, après la pause) — nouvelle conversation GARDIEN + EXP21

- Nouvelle conversation créée à la demande du propriétaire : « ORION GARDIEN — or en détention longue » (session GARDIEN, branche
  feature/orion-protocol-v1) ; elle a lu la passation et fait le point sur l'or (variante C). Pas de fusion des branches (redémarrerait le bot réel).
- Le propriétaire demande de se concentrer sur le projet actuel et sa nouvelle architecture (le passé eToro/Kraken = information seulement).
- Pistes « hors prix » listées (blockchain/MVRV, flux ETF, taux réels et dollar, liquidité mondiale, régime de volatilité) et transmises à la conversation GARDIEN.
- **EXP21** (`lab/results/EXP21_or_taux_dollar.md`) : taux réels (TIP) et dollar (DXY) comme filtre pour l'or → **REJETÉ** ; garder l'or fait mieux.

## Suite (13/12) — EXP22 : données de la blockchain pour le GARDIEN

- Accès `community-api.coinmetrics.io` ajouté (accepté). **EXP22** (`lab/results/EXP22_blockchain_gardien.md`) : MVRV, Hash Ribbons, réserves des
  plateformes comme filtres du gardien → **tous REJETÉS**. MVRV au 12/12/2026 = 0,93 (zone de capitulation historique, information de contexte).
- Précision du propriétaire : le but n'est pas d'anticiper mais de **réagir vite** sur confirmation, avec stop-loss / take-profit pour sécuriser.

## Prochaine action

1. Validation du plan par le propriétaire (+ réponses aux questions ci-dessous).
2. Vérifier les coûts réels IG / eToro (écart, frais de nuit, taille minimale, API).
3. Télécharger les données, lancer EXP15.

## En attente du propriétaire

- GO sur le plan et les critères de la phase 1 bis.
- Accepte-t-il de garder une position la nuit / quelques jours (frais de nuit) ?
- Sur eToro web : la ligne « API Key Management » apparaît-elle (Réglages → Trading) ? Ne PAS créer de clé.
- THUNDER : simulation sans argent (compte démo) ou pause.
- GARDIEN (dans sa conversation) : décider si l'on poursuit l'idée or (D ou C) ; vérifier PAXG chez Kraken (MiCA).
