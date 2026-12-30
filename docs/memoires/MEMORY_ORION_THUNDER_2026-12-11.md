# MEMORY — ORION THUNDER — 11/12/2026

> Mémoire de fin de conversation (sous-projet ORION THUNDER, le bot rapide). Aucun secret.
> Plan complet : `docs/thunder/PLAN_ORION_THUNDER.md`.

## État au 11/12/2026

- **Projet créé aujourd'hui.** Nom choisi par le propriétaire : **ORION THUNDER** (« Pulsar » refusé).
- **GO du propriétaire** pour lancer les phases 0 (vérifier les plateformes à frais bas) et 1 (laboratoire).
- Branche GitHub dédiée : `orion-thunder` (jamais déployée, ne touche jamais au bot réel ORION GARDIEN).
- Conversation séparée créée : « Projet ORION bot de trading — ORION THUNDER ».
- Aucun code THUNDER, aucune plateforme choisie, aucun argent engagé.

## Pourquoi THUNDER

Le gardien (2-3 trades/an) protège le capital mais ne correspond pas à l'objectif de revenu quotidien du propriétaire.
Le scalping de 2025 a échoué à cause des frais Kraken (0,8 % par ordre immédiat). THUNDER cherche des frais 15 à 40 fois plus bas
(contrats à terme) et teste AVANT de miser.

## Séance 2 (conversation THUNDER) — phase 0 FAITE

Rapport complet : `docs/thunder/PHASE0_PLATEFORMES_2026-12-11.md` (tableau comparatif, fiscalité, sources).

- **Règle AMF du 19/11/2026** (publiée ~03/12) : perpétuels crypto = règles CFD pour les particuliers → levier 10 max sur BTC/ETH
  (plateforme qualifiante, sinon 2), pas de solde négatif, fermeture automatique, pas de bonus. Sans effet pour nous (levier 1-2 prévu).
- **MiCA ne suffit pas pour les contrats à terme : il faut MiFID II.** Binance, Bybit EU, Bitget : pas de futures pour les Français.
- **Plateformes possibles** : Kraken Derivatives EU (CySEC, 0,02 % maker / 0,05 % taker au palier 1), Coinbase Futures EU (CySEC, France incluse),
  OKX X-Perps (Malte, frais à vérifier). Forex (IG, IBKR) en comparaison : ≈ 0,01 % par aller-retour mais marché beaucoup moins volatil.
- **Coût aller-retour** : Kraken spot 0,80-1,60 % → Kraken perpétuels 0,04-0,10 % (16 à 20 fois moins).
- **Funding mesuré** (archives Binance 2024 → 11/2026) : ≈ 0,006 % par 8 h pour BTC et ETH → négligeable en intraday.
- **Fiscalité** : futures MiFID = probablement « instruments financiers à terme » (art. 150 ter CGI, flat tax 31,4 %, 2042) — à confirmer par un comptable ;
  déclarer les comptes étrangers (3916-bis / 3916).
- `futures.kraken.com` est bloqué par le réseau de l'environnement Claude ; `data.binance.vision` est accessible.

## Décisions

- Recommandation (en attente d'accord) : phase 1 sur **Kraken Derivatives EU, perpétuels BTC/USD et ETH/USD**.
  Coûts de test fixés : 0,14 %/aller-retour (immédiat + glissement), 0,04 % (limit), 0,28 % (prudent, frais doublés — doit rester positif).

## Prochaine action

1. Réponses du propriétaire aux 4 questions ci-dessous.
2. **Phase 1** : écrire les critères de réussite AVANT les tests, puis laboratoire intraday (5 min, 15 min, 1 h) sur BTC/ETH,
   d'abord avec les données Binance (accessibles), puis contrôle avec les données Kraken si l'accès est autorisé.

## En attente du propriétaire

- Capital envisagé à terme pour THUNDER.
- Accord sur Kraken Derivatives EU pour la phase 1.
- Ajouter ou non EUR/USD (forex) en comparaison.
- Autoriser ou non `futures.kraken.com` dans l'environnement Claude.
