# MEMORY — ORION GARDIEN — 13/12/2026

> Mémoire de fin de conversation (sous-projet ORION GARDIEN). Aucun secret.
> Mémoire vivante : `docs/MEMORY_ORION.md` · laboratoire : `docs/LAB_JOURNAL.md` (EXP21).

## État au 13/12/2026

- Bot réel : inchangé, EN EUROS, 20 € intacts (BTC/EUR ≈ 43 600 € le 10/12, régime baissier).
- Variante rapide EMA10/30 en simulation parallèle : en euros.

## Décision du propriétaire

- **Variante C : 50 % gardien BTC + 50 % or (PAXG chez Kraken), rééquilibrée.** (Passation depuis THUNDER, EXP18.)

## Contexte

- **ORION THUNDER mis en pause** le 13/12 par le propriétaire : aucune stratégie rapide rentable une fois les frais payés (branche `orion-thunder`).

## Fait aujourd'hui

- **EXP21** (conditions réelles, 16 réglages) : perte max divisée par 2 (-17 à -24 % au lieu de -34 à -39 %) ; depuis 2024 rendement +22 %/an
  (gardien seul +19 %) ; en 2020-2023 rendement plus faible (+37 % au lieu de +64 %/an : prix de la protection).
- Meilleur réglage : **rééquilibrer seulement si l'écart dépasse 10 points** (vérifié chaque mois, ≈ 1 fois par an) : 3 critères remplis.
- PAXG/EUR Kraken suit bien l'or (≈ -0,55 %/an d'écart).

## En attente du propriétaire

1. Choix du rééquilibrage : **si l'écart dépasse 10 points** (recommandé) ou chaque 1er janvier.
2. Vérifier dans l'appli Kraken qu'il peut acheter du PAXG en euros (statut MiCA incertain).
3. Montant : avec 20 €, le rééquilibrage est impossible (minimum Kraken ≈ 4 €) → au moins ≈ 50-100 € pour le réel.

## Prochaine action

- Étape 2 : **simulation en parallèle** dans le bot (portefeuille fictif 50/50, page de comparaison, aucun ordre réel), après le choix du rééquilibrage.

## Suite (13/12, conversation GARDIEN)

- Conversation GARDIEN ouverte à la demande du propriétaire ; THUNDER en pause. Passation, EXP18 et mémoire THUNDER relues.
- **Veille du 13/12 récupérée** : `docs/veille/VEILLE_2026-12-13.md`. Pas de signal ; BTC/EUR 44 186 € (clôture 12/12),
  EMA20 48 757 / EMA50 56 116 / EMA200 62 924 € → achat seulement au-dessus de ≈ 63 000 € (+42 %).
  Maintenance Kraken du système d'ordres le 14/12 de 11 h à 12 h (Paris), ordres permis. ccxt 4.5.97 : sans impact.
- Point fait au propriétaire : C (50/50, choisie) contre D (parking), PAXG/EUR, montant, étapes. **Aucune modification du bot.**
- Rappel : l'étape « laboratoire » est déjà faite (EXP21). Prochaine étape technique = simulation en parallèle, dès que les 3 réponses sont données.

## Message reçu de THUNDER (13/12, accord du propriétaire)

- Pistes « hors prix » à tester au labo GARDIEN, une à la fois, critères fixés avant : blockchain (MVRV, réserves des plateformes),
  flux des ETF bitcoin, taux réels et dollar, liquidité mondiale, régime de volatilité.
- THUNDER a testé taux réels + dollar comme filtre pour l'or (`lab/results/EXP21_or_taux_dollar.md`, branche `orion-thunder`) : **rejeté**,
  garder l'or fait mieux → renforce la variante C. Numérotation : prochaine expérience GARDIEN = **EXP22**.
- Souhait du propriétaire : raisonner sur l'architecture actuelle ; les essais passés (eToro, Kraken) servent d'information.

## Second message de THUNDER (13/12)

- EXP22 (branche `orion-thunder`) : données de la blockchain comme filtres du gardien → **les 4 rejetées** (0 à 19 % des réglages).
  MVRV BTC = 0,93 au 12/12 (zone de capitulation, information seulement, pas un signal du gardien).
- **Esprit du projet (propriétaire) : ne pas anticiper ; réagir vite sur confirmation, avec stop-loss et take-profit pour sécuriser.**
- Le take-profit (prise de bénéfice partielle ou totale) n'a jamais été testé sur le gardien → candidat EXP23, critères à fixer avant.
- Pistes hors prix restantes : flux ETF, taux réels/dollar pour le BTC, liquidité mondiale, régime de volatilité.
