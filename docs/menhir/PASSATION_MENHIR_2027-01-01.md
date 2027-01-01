# Passation — projet MENHIR (ouvert le 01/01/2027)

## Ce qu'est MENHIR (mots du propriétaire, 30/12/2026)
« Le projet MENHIR concerne uniquement la gestion du portefeuille (compte-titres) (PEA) sur Trade Republic. »
- C'est un projet **distinct** d'ORION (bot crypto Kraken) et de THUNDER GOLD (or en démo eToro), mais les projets
  **se servent les uns les autres** : voir `docs/BASE_PROJETS.md`. Le but du propriétaire est « d'avoir le plus de cordes à notre arc ».
- **Aucune trace antérieure** de MENHIR n'a été retrouvée (Google Drive, dépôt, conversations Claude). On part donc de zéro ;
  demander au propriétaire s'il a des notes ailleurs.

## Le propriétaire
- Il connaît le trading, mais il est **néophyte en informatique**. Toujours en français simple, avec les termes expliqués en une phrase.
- On construit ensemble : proposer, expliquer, le laisser décider de tout ce qui touche à l'argent.

## Règles MENHIR
- **Aucun ordre passé par Claude.** Le propriétaire agit lui-même dans l'appli Trade Republic.
  À notre connaissance, Trade Republic n'a pas d'accès officiel pour les programmes (API) : à vérifier, et ne pas utiliser d'accès non officiel.
- **Jamais d'identifiant, de mot de passe, d'IBAN ni de numéro de compte.** Pour montrer le portefeuille, des captures d'écran
  **masquées** suffisent (lignes, quantités, prix de revient, montants).
- Chaque règle d'investissement (répartition, rééquilibrage, filtre de tendance…) est **mesurée au laboratoire** (`lab/`) avant d'être
  proposée, avec des critères écrits avant. Toujours raisonner **net de frais** (frais par ordre, écart achat/vente, frais des ETF).
- Fiscalité (PEA, compte-titres) : citer des sources officielles et dater chaque information. Elle évolue.
- Mémoire datée `docs/memoires/MEMORY_MENHIR_AAAA-MM-JJ.md` à chaque fin de séance, envoyée au propriétaire et poussée sur `menhir`.
  Tenir `docs/BASE_PROJETS.md` à jour pour la partie MENHIR.

## Plan proposé (à valider avec le propriétaire)
- **Phase 0 — inventaire** (première séance). Questions à poser, une à la fois, simplement :
  1. Qu'y a-t-il aujourd'hui sur le PEA et sur le compte-titres ? Pour chaque ligne : nom, montant, prix de revient.
  2. Quelle est la date d'ouverture du PEA ? Elle compte pour la fiscalité.
  3. Y a-t-il des versements réguliers, et des plans d'épargne programmés ?
  4. Quel est l'objectif (revenu, capital, retraite…), et dans combien de temps ?
  5. Quelle baisse temporaire du portefeuille serait supportable ?
  6. Quelle place pour l'or, la crypto et les autres projets dans l'ensemble du patrimoine ?
- **Phase 1 — diagnostic** :
  - diversification ;
  - frais réels chez Trade Republic, avec la source officielle ;
  - éligibilité PEA des lignes ;
  - comparaison avec un portefeuille simple de référence.
- **Phase 2 — règles mesurées au labo** : par exemple, versements réguliers purs contre versements modulés par la tendance (EMA200),
  ou part d'or en compte-titres (leçon d'EXP21 côté GARDIEN). Données d'ETF : Yahoo Finance (`query1.finance.yahoo.com`, accessible).
- **Phase 3 — suivi** : un tableau de bord et des rappels de rééquilibrage. Les ordres restent passés à la main par le propriétaire.

## Leçons déjà prouvées qui peuvent servir (laboratoire ORION)
- Seul le suivi de tendance **journalier ou plus lent** est solide. Le trading rapide perd, net de frais.
- Ne pas vendre à découvert contre une tendance de fond. Le levier et les frais de nuit détruisent les positions longues.
- L'or à côté d'un actif risqué a divisé la perte maximale par environ 2 (EXP21).
