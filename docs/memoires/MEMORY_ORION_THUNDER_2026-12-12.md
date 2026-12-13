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

## Suite de la séance (12/12) — phase 1 FAITE

- Propriétaire : critères validés, rester sur BTC/ETH (pas de forex), et regarder quel marché est le meilleur, **or compris**
  (il a plusieurs années d'expérience du trading de l'or).
- **EXP14** (`lab/results/EXP14_thunder_intraday.md`) : 1 080 variantes, **aucune ne passe les critères** ; 4/1 076 positives en contrôle.
  Gain brut par trade ≈ 0 en 5-15 min, ≈ 0,01-0,02 % en 1 h, contre 0,14 % de coût. Moins mauvais : ETH 1 h cassure Bollinger (non robuste).
- **EXP14a** (marchés) : ratio amplitude/coût = BTC 26, ETH/SOL/XRP 33, **or (PF_XAUUSD) 11**. L'or est listé chez Kraken mais
  2,5-3× moins favorable ; mouvements horaires de l'or plutôt « qui reviennent » (retour à la moyenne).
- Conformément à la règle : **pas de phase 2, 0 € engagé.**

## Prochaine action (décision du propriétaire)

1. Piste A : horizons plus longs (4 h, swing 1-5 jours) sur perpétuels Kraken, achat ET vente — mêmes critères, à fixer avant.
2. Piste B : l'or chez un courtier régulé à écart très bas (CFD or), avec l'expérience du propriétaire — phase 0 courte à faire d'abord.
3. Piste C : arrêter THUNDER, se concentrer sur le GARDIEN.

## En attente du propriétaire

- Choix entre les pistes A, B, C.
