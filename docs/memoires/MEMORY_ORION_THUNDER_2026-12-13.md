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

## Prochaine action

1. Validation du plan par le propriétaire (+ réponses aux questions ci-dessous).
2. Vérifier les coûts réels IG / eToro (écart, frais de nuit, taille minimale, API).
3. Télécharger les données, lancer EXP15.

## En attente du propriétaire

- GO sur le plan et les critères de la phase 1 bis.
- Accepte-t-il de garder une position la nuit / quelques jours (frais de nuit) ?
- A-t-il toujours son compte eToro (pour lire les écarts réels de l'or et d'EUR/USD) ?
