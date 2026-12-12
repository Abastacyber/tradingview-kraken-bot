# MEMORY — ORION THUNDER — 12/12/2026

> Mémoire de fin de conversation (sous-projet ORION THUNDER). Aucun secret.
> Plan : `docs/thunder/PLAN_ORION_THUNDER.md` · Phase 0 : `docs/thunder/PHASE0_PLATEFORMES_2026-12-11.md` · Critères phase 1 : `docs/thunder/PHASE1_CRITERES.md`.

## État au 12/12/2026

- Phase 0 terminée (11/12). **Décisions du propriétaire (12/12) : Kraken Derivatives EU ; capital envisagé ≈ 100 €.**
- Accès réseau `futures.kraken.com` ajouté à l'environnement Claude (accepté par le propriétaire) → API publique Kraken Futures fonctionnelle.
- Vérifié sur l'API : taille minimale 0,0001 BTC (PF_XBTUSD) et 0,001 ETH (PF_ETHUSD) → compatibles avec 100 € ;
  funding Kraken horaire, moyenne 12 mois ≈ 0,0034 % par 8 h (BTC) ; historique funding ≈ 1 an.
- **Critères de la phase 1 écrits AVANT tout test** (`PHASE1_CRITERES.md`) : coût 0,14 %/aller-retour (base), 0,28 % (prudent, doit rester positif),
  ≥ 200 trades, profit factor ≥ 1,2, gain moyen ≥ 0,28 %/trade, 60 % de réglages voisins positifs, 2 années sur 3, drawdown ≤ 20 %,
  meilleur que 95 % de stratégies au hasard, confirmation sur données Kraken. 7 familles de stratégies (Heikin Ashi, MACD, Connors RSI,
  Bollinger, cassure d'ouverture, VWAP, momentum), achat seul et achat + vente, 5 min / 15 min / 1 h.
- Réalisme expliqué : avec 100 €, 0,1 %/jour (déjà exceptionnel) = 0,10 €/jour ; 1 €/jour = 1 %/jour = irréaliste.
- Aucun argent, aucun compte, aucune clé API. Rien touché sur `feature/orion-protocol-v1`.

## Prochaine action

1. Le propriétaire relit les critères (il peut en demander d'autres AVANT le lancement).
2. Écrire et lancer `lab/exp14_thunder_intraday.py` → rapport `lab/results/EXP14_thunder_intraday.md` + entrée LAB_JOURNAL.

## En attente du propriétaire

- Validation des critères de la phase 1.
- Forex EUR/USD en comparaison : oui / non (pas encore répondu).
