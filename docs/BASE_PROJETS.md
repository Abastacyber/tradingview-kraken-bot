# Base des projets du propriétaire — AEGIS · ORION GARDIEN · ORION THUNDER GOLD · MENHIR

> Créée le 30/12/2026 à la demande du propriétaire : « des projets distincts, mais qui doivent se servir les uns les autres…
> le but est d'avoir le plus de cordes à notre arc ».
> Fichier de référence commun : chaque conversation le lit en début de séance et le met à jour quand un projet change.
> Version de référence : branche `feature/orion-protocol-v1`. Une copie se trouve sur la branche `thunder-gold`.

## 1. Fiche d'identité des projets

| Projet | But | Plateforme | État au 30/12/2026 | Argent réel | Conversation | Où sont les fichiers |
|---|---|---|---|---|---|---|
| **AEGIS** | Ancien projet : indicateurs de trading (Heikin Ashi, Bollinger, MACD, Connors RSI) et script « AFYH GOLD » | TradingView, eToro | **Archivé**, sert de réservoir d'idées | Non | — | Google Drive (scripts Pine, documents AEGIS) |
| **ORION GARDIEN** | Bot prudent : suit la tendance journalière du bitcoin, stop 12 ATR | Kraken (bot sur Render) | **EN RÉEL** depuis le 25/11/2026 (20 €). En euros, attend un signal. Simulations en parallèle : variante rapide, **panier gardien + or 50/50** | Oui (20 €) | « Projet ORION — ORION GARDIEN (2) » (depuis le 01/01/2027) | branche `feature/orion-protocol-v1` |
| **ORION THUNDER GOLD** (ex-THUNDER, renommé le 30/12/2026) | Trading rapide de l'or (day trading), d'abord en **compte démo** avec un journal chiffré | eToro (démo), laboratoire `lab/` | **Démo seulement.** Labo : aucune méthode rapide validée (EXP14-EXP23) | **Non** (démo) | « Projet ORION — THUNDER GOLD » | branche `thunder-gold` (historique THUNDER gardé sur `orion-thunder`) ; journal : `docs/thunder_gold/JOURNAL_DEMO_ETORO_OR.xlsx` |
| **MENHIR** | **Uniquement** la gestion du portefeuille long terme : compte-titres et PEA | Trade Republic | **Démarré le 01/01/2027** : phase 0, l'inventaire. Aucune information antérieure retrouvée (Drive, dépôt, conversations) | À définir (ordres passés par le propriétaire) | « Projet MENHIR — portefeuille Trade Republic (PEA + compte-titres) » | branche `menhir`, dossier `docs/menhir/` |

## 2. Comment les projets se servent les uns les autres

| De → vers | Ce qui est partagé |
|---|---|
| **Laboratoire ORION → tous** | Le même banc d'essai (`lab/`) : données, frais et glissement réalistes, étude/contrôle, critères écrits AVANT. Toute idée de n'importe quel projet y passe avant l'argent réel. |
| **AEGIS → THUNDER GOLD** | Les indicateurs et le script AFYH GOLD, testés en EXP09, EXP19 et EXP23. La démo eToro vérifie si le filtrage humain apporte quelque chose. |
| **GARDIEN → MENHIR** | Ce qui marche le mieux selon le labo : **suivre la tendance de fond en journalier**, ne pas vendre à découvert, peu de transactions, frais faibles. Idée à tester : utiliser un filtre de tendance (EMA200) pour moduler les achats du PEA, plutôt que pour trader. |
| **GARDIEN ↔ MENHIR** | L'**or** : le panier 50/50 (EXP21) protège le gardien. Côté MENHIR, l'or via un ETC (hors PEA, compte-titres) pourrait jouer le même rôle. À vérifier sur Trade Republic. |
| **THUNDER GOLD → tous** | Le relevé eToro et la démo mesurent la **discipline** (règles respectées ou non). Les leçons s'appliquent à toute décision manuelle. |
| **Veille hebdomadaire → tous** | Une seule veille (Kraken, fiscalité France : DAC8, PEA, plus-values) ; elle pourra ajouter Trade Republic et le PEA quand MENHIR démarrera. |
| **Fiscalité → tous** | Crypto : 31,4 % sur les plus-values (2086, 3916-bis). PEA : régime propre (à préciser dans MENHIR). À tenir à jour par la veille. |

## 3. Registre des leçons (ce que les données ont prouvé)

| Leçon | Preuve | Concerne |
|---|---|---|
| Le **suivi de tendance journalier** est le seul résultat solide du labo | EXP02, EXP06, EXP21 | tous |
| Plus l'horizon est court, plus le gain par trade est proche de zéro : les frais deviennent tout le résultat | EXP01, EXP14, EXP19, EXP23 | THUNDER GOLD |
| Vendre à découvert contre une tendance de fond haussière détruit le résultat | EXP07, EXP20, relevé eToro (−496 $) | tous |
| Le levier transforme un petit mouvement en grosse perte ; les frais de nuit mangent les CFD gardés longtemps | EXP15, EXP16 | THUNDER GOLD, MENHIR |
| Ajouter des indicateurs (AEGIS, COT, blockchain, Heikin Ashi) n'a pas amélioré le gardien | EXP09, EXP11, EXP13, EXP22 | GARDIEN |
| L'or à côté du gardien divise la perte maximale par environ 2 | EXP21 (−18 % au lieu de −34 %) | GARDIEN, MENHIR |
| Garder l'or a battu toutes les méthodes rapides sur l'or (+78 % en 2024-2026) | EXP16, EXP23 | THUNDER GOLD, MENHIR |

## 4. Règles communes à tous les projets

- Pas d'argent réel sans **GO explicite** du propriétaire. Toujours raisonner **net de frais**.
- Aucun paramètre inventé : il est mesuré dans le labo, avec des critères écrits avant le test.
- Jamais de secret (clé API, mot de passe) dans un fichier, un commit ou un message.
- Chaque projet a sa conversation, sa mémoire datée (`docs/memoires/MEMORY_<PROJET>_AAAA-MM-JJ.md`) et ne touche pas aux fichiers des autres projets sans le dire.
- **Règle du 30/12/2026 : quand une conversation a été compactée** (l'historique a été résumé automatiquement) **ou perd en qualité**,
  Claude prépare une passation (mémoire datée + état + prochaine action), lance une nouvelle conversation pour le même projet,
  puis archive l'ancienne avec l'accord du propriétaire.
