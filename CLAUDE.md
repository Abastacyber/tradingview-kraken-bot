# Consignes permanentes — projet ORION

## Le propriétaire du projet
- Connaît le trading ; **néophyte en informatique** (GitHub, Render,
  Python, fichiers de config : à expliquer simplement).
- Toujours répondre **en français**, simplement, en expliquant les termes techniques en une phrase.
- Lui donner des actions concrètes et courtes quand il doit faire quelque chose lui-même.
- On construit ensemble : proposer, expliquer, laisser décider sur les choix importants
  (stratégie, argent, passage LIVE).

## Au début de chaque séance
0. **Sur la branche `menhir` (conversation MENHIR)** : lire d'abord `docs/menhir/PASSATION_MENHIR_2027-01-01.md`,
   la dernière mémoire `docs/memoires/MEMORY_MENHIR_*.md` et `docs/BASE_PROJETS.md`. Les étapes 3 et 4 ci-dessous (veille ORION, bot réel)
   ne concernent PAS MENHIR. Ne jamais pousser sur `feature/orion-protocol-v1`. Ne jamais passer d'ordre : le propriétaire agit lui-même sur Trade Republic.
1. Lire `docs/MEMORY_ORION.md` (état actuel + prochaine action) et `docs/BASE_PROJETS.md`.
2. Lire la dernière entrée de `docs/LAB_JOURNAL.md` et le dernier fichier de `docs/veille/`.
3. Récupérer la ou les veilles hebdomadaires non encore enregistrées. La veille automatique
   (tâche programmée « Veille ORION hebdomadaire », id `trig_01XpYiBBrRqTeStQxWpSLrLb`, dimanche 19h36 Paris)
   n'a PAS le droit d'écrire sur GitHub : son rapport complet est le dernier message de sa session.
   → `get_trigger` (outils claude-code-remote) → `last_run.session_id` → `list_events` (kinds assistant)
   → enregistrer le rapport dans `docs/veille/VEILLE_AAAA-MM-JJ.md` et ajouter une ligne datée dans la mémoire.
   Autre tâche programmée : rappel unique le 15/01/2027 (`trig_01QmCxQtv1ZUphsgCVjyQowt`) ; son rapport se récupère de la même façon.
4. ORION tourne EN RÉEL depuis le 25/11/2026 (enveloppe 20 €) : limiter les envois sur `feature/orion-protocol-v1` (chaque envoi redémarre le bot) ;
   tester avant tout envoi ; toute modification des ordres réels = Effort « Élevé » et accord du propriétaire.

## Les projets du propriétaire (base commune : `docs/BASE_PROJETS.md`, à lire et tenir à jour)
- **ORION GARDIEN** (bot prudent, EN RÉEL) : branche `feature/orion-protocol-v1` (déployée sur Render).
- **ORION THUNDER GOLD** (ex-THUNDER, renommé le 30/12/2026) : trading rapide de l'or, en **compte démo eToro** seulement,
  avec le journal `docs/thunder_gold/JOURNAL_DEMO_ETORO_OR.xlsx`, plus le laboratoire. Branche **`thunder-gold`**, jamais déployée ;
  l'historique de THUNDER reste sur `orion-thunder`. Conversation séparée.
  Une session THUNDER GOLD ne pousse JAMAIS sur `feature/orion-protocol-v1` et ne touche jamais au bot réel.
- **MENHIR** : **uniquement** la gestion du portefeuille long terme (compte-titres + PEA) sur Trade Republic. Branche **`menhir`**
  (dossier `docs/menhir/`, jamais déployée), conversation séparée depuis le 01/01/2027. Une session MENHIR ne pousse JAMAIS sur
  `feature/orion-protocol-v1`, ne touche jamais au bot ORION, et ne passe aucun ordre : c'est le propriétaire qui agit sur Trade Republic.
- **AEGIS** : ancien projet (Google Drive), réservoir d'idées et d'indicateurs.
- Les projets sont distincts mais se servent les uns les autres (laboratoire, leçons, veille) : voir `docs/BASE_PROJETS.md`.

## Conversation compactée = nouvelle conversation (règle du propriétaire, 30/12/2026)
- Quand une conversation a été compactée (historique résumé automatiquement) ou perd en qualité : le dire au propriétaire,
  écrire la mémoire datée, lancer une nouvelle conversation pour le même projet avec une passation complète
  (outil `create_session`, même environnement, même branche), puis archiver l'ancienne avec son accord.

## À la fin de chaque séance
- **OBLIGATOIRE (demande du propriétaire, 11/12/2026) : créer un fichier mémoire daté et nommé d'après le sous-projet** :
  `docs/memoires/MEMORY_ORION_GARDIEN_AAAA-MM-JJ.md`, `docs/memoires/MEMORY_ORION_THUNDER_GOLD_AAAA-MM-JJ.md` ou `docs/memoires/MEMORY_MENHIR_AAAA-MM-JJ.md`
  (état, ce qui a été fait, décisions, prochaine action, aucun secret), l'envoyer au propriétaire (SendUserFile)
  et le pousser sur la branche du sous-projet. Si un fichier du même jour existe déjà, le compléter.
- Mettre à jour `docs/MEMORY_ORION.md` : ligne « Dernière mise à jour : JJ/MM/AAAA »,
  tableau d'état, prochaine action, et **une nouvelle ligne datée** dans le journal des mises à jour.
- Toute expérience du laboratoire → entrée datée dans `docs/LAB_JOURNAL.md`.

## Règles de sécurité (non négociables)
- **Ne jamais passer LIVE** (DRY_RUN=false) sans décision GO explicite du propriétaire du projet.
- Ne jamais écrire de secret / clé API dans un fichier, un commit ou un message.
- Une seule modification technique à la fois ; tester avant de continuer (`pytest -q`).
- Ne pas inventer de paramètre de trading : le mesurer dans le laboratoire (`lab/`).
- Toujours raisonner **net de frais** (frais Kraken + glissement).

## Repères techniques
- Bot : `app.py` (Flask + ccxt), déployé sur Render, branche `feature/orion-protocol-v1`.
- Tests : `pytest -q` (dépendances : `requirements.txt` + `requirements-dev.txt`).
- Laboratoire : `lab/` (voir `lab/README.md`), résultats dans `lab/results/`.
- Script de test DRY_RUN pour le propriétaire (PowerShell) : `tools/orion_test_dry_run.ps1`.
