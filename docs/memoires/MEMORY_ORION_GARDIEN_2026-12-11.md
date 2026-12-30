# MEMORY — ORION GARDIEN — 11/12/2026

> Mémoire de fin de conversation (sous-projet ORION GARDIEN, le bot prudent en réel). Aucun secret.
> Mémoire vivante complète : `docs/MEMORY_ORION.md` · vue d'ensemble : `docs/MEMORY_ORION_COMPLET.md`.

## État au 11/12/2026

- **Bot réel** (Render, branche `feature/orion-protocol-v1`) : fonctionne, vérification chaque heure (dernier jour enregistré : 10/12).
- **Position : EN EUROS**, enveloppe réelle **20 € intacte**. Sortie du 06/11 à 67 989 € → la chute jusqu'à 39 888 € (clôture du 05/12) a été évitée.
- **Marché** : BTC/EUR 43 582 € (clôture 10/12), régime baissier. Achat seulement si retour durable vers 64 000-68 000 €.
- **Variante rapide EMA10/30** (simulation parallèle, `/gardien/comparaison`) : en euros aussi.
- Bougie **Heikin Ashi** du jour affichée pour information sur `/gardien/signal`.

## Fait récemment

- 30/11 → 01/12 : EXP07 à EXP13 au laboratoire (vente à découvert, taille selon volatilité, AEGIS, panier, COT, règles rapides,
  Heikin Ashi) : **aucune variante ne bat le gardien BTC à 100 %**.
- 01/12 : option A en ligne (variante rapide simulée).
- 04/12 : point de marché (krach du 03/12) ; 11/12 : veille du 06/12 récupérée.
- **11/12 : lancement du sous-projet ORION THUNDER** (bot rapide, frais bas), dans une conversation et une branche séparées.

## Décisions en attente du propriétaire

- Montant d'un éventuel **versement** sur l'enveloppe réelle (fonction « versement » à coder avec GO).
- **Alerte « gros mouvement de marché »** sur le téléphone : oui / non.

## Prochaine action

- Laisser tourner ; comparer gardien et variante rapide quand chacun aura fait un trade.
- À chaque séance : récupérer la veille du dimanche, vérifier `/health`.
