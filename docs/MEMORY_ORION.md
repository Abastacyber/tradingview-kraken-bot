# ORION — MÉMOIRE VIVANTE

**Dernière mise à jour : 01/01/2027**
**Statut : GARDIEN RÉEL actif depuis le 25/11/2026 (enveloppe 20 €) — en euros, en attente du signal d'achat**

Ce fichier est LA mémoire du projet. Il est mis à jour (avec la date) à chaque séance de travail.
Historique long et philosophie : Bible ORION sur Google Drive (dossier « PROJECT ORION BIBLE »).
Vue d'ensemble pour reprendre de zéro : `docs/MEMORY_ORION_COMPLET.md` (ce fichier-ci fait foi en cas d'écart).
Conclusions chiffrées : `docs/LAB_JOURNAL.md`. Veille : `docs/veille/`.
Ne jamais écrire de secret ou de clé API dans ce fichier.

---

## 1. Le but

Un bot de trading personnel, conçu avec et pour le propriétaire, autonome, intelligent et **rentable net de frais**.
Pas de copy trading : on s'inspire de ce qui a fait ses preuves, on construit le nôtre.
Philosophie : TradingView analyse → ORION décide → Kraken exécute → tout est documenté.
Priorités : capital avant profit · net avant brut · qualité sans sur-filtrage · mesurer avant de modifier.

## 2bis. Qui fait quoi (en simple)

Deux circuits distincts :
- **Circuit du trade (temps réel) :** TradingView (Pine Script repère le setup) → message webhook
  (protocole orion-v1 + mot de passe) → Render (app.py = ORION contrôle, décide, dimensionne)
  → Kraken (exécute, détient l'argent).
- **Circuit de fabrication (quand on change le code) :** Claude → GitHub (version officielle du code
  + historique) → Render recharge automatiquement la nouvelle version.
- GitHub n'est **jamais** sur le chemin d'un trade. Le laboratoire (`lab/`) est hors circuit.
- Qui touche quoi : Pine/TradingView = le propriétaire (copier-coller fourni par Claude) ;
  GitHub = Claude ; réglages Render (DRY_RUN, clés) = le propriétaire, rarement, après discussion ;
  Kraken (argent, clés API, frais) = le propriétaire.

## 2. Où on en est

| Élément | État |
|---|---|
| Service Render `tv-krkn-bot-v2` | en ligne, **MODE RÉEL depuis le 25/11/2026 16:24 UTC** (DRY_RUN=false, GARDIEN_REEL=true, enveloppe 20 €) |
| Branche de travail GitHub | `feature/orion-protocol-v1` |
| Sizing DRY_RUN (bug 25 € → 0.00005 BTC) | corrigé ; **test réel PASS le 11/11** : 25 € → 0,00037217 BTC à 67 071 €, sizing_source=dry_run_virtual, stop Pine 3,03 %, SELL + nettoyage d'état OK |
| `render.yaml` DRY_RUN=false (danger) | corrigé le 10/11 → `true` |
| Tests automatiques | 113 tests (28/12), tous PASS (dont 13 scénarios du gardien réel contre un faux Kraken) (dont rejeu historique bot = labo, qui demande l'historique du labo téléchargé) |
| **Gardien journalier — étape 1** (signal en lecture seule) | **fait le 20/11** : `gardien.py` + page `/gardien/signal` ; parité exacte avec le labo testée ; aucun ordre |
| **Gardien — étape 3** (portefeuille simulé) | **fait le 20/11** : enveloppe `GARDIEN_CAPITAL_EUR` (100 € simulés), ordres limit simulés 0,40 %, `/gardien/portefeuille` ; fichier en /tmp (non durable → étape 4) |
| Webhook TradingView BUY/SELL | **désactivé le 20/11** (`WEBHOOK_TRADING_ENABLED=false`) : le gardien est le seul décideur ; PING fonctionne. Le script `tools/orion_test_dry_run.ps1` (ancien flux) n'est plus utile |
| **Gardien — étape 4** (mémoire durable) | **code fait le 20/11** : dossier `GARDIEN_DATA_DIR` (défaut /tmp) ; portefeuille + journal relus au redémarrage ; fichier abîmé mis de côté, jamais effacé ; `/health` affiche `gardien_stockage_durable`. ✅ **VALIDÉ le 20/11** : disque Render `/var/data` (1 Go) + `GARDIEN_DATA_DIR=/var/data` ; `/health` → `gardien_stockage_durable: true`, `creds_ok: true` (nouvelle clé). Le portefeuille simulé repart de 100 € au 20/11 (premier démarrage sur le disque) |
| **Gardien — étape 5** (stop de protection, SIMULÉ) | **en ligne le 22/11** (option A, EXP06) : stop suiveur = plus haut depuis l'achat − 12 × ATR14 journalier, jamais redescendu ; vente simulée taker 0,80 % + 0,50 % de glissement ; rattrapage des jours manqués (panne) ; contrôle horaire du plus bas du jour Kraken. **Rejeu historique** : le code du bot retrouve exactement les trades du labo (BTC et ETH, 12 et 3 ATR). Visible sur `/gardien/portefeuille`. Aucun ordre réel |
| **Gardien — étape 6** (essais virtuels) | **mode d'essai fait le 22/11** : `/gardien/essai?debut=AAAA-MM-JJ&fin=AAAA-MM-JJ` (+ `panne_debut`, `panne_jours`, `stop_atr`, `capital`) rejoue le VRAI code (signal + stop + portefeuille) sur le passé ; **page lisible `/gardien/essai/page`** (résumé, graphique, opérations, raccourcis, lisible sur téléphone) ; portefeuille d'essai séparé, aucun ordre. Historique fourni : `data/btceur_journalier.csv` (2020-2026) + Kraken. Reste : période de simulation en direct (plusieurs semaines) |
| **Gardien — étape 7 (préparation)** | **24/11** : `gardien_live.py` sait passer achat limit, vente limit et stop « stop-loss » chez Kraken (vérifié contre le vrai ccxt). **Ordre-test** `/gardien/ordre-test?secret=…` : mode **validation** (Kraken examine achat/stop/vente sans exécuter, aucun argent) utilisable maintenant ; mode **réel** (aller-retour ≤ 20 €, stop posé puis retiré) VERROUILLÉ tant que `GARDIEN_ORDRE_TEST_AUTORISE=true` n'est pas réglé sur Render (GO du propriétaire) + `&confirmer=OUI`, 1 fois / 10 min. **Ordres AUTOMATIQUES branchés le 24/11** (gardien réel) derrière un **DOUBLE VERROU** : `DRY_RUN=false` **ET** `GARDIEN_REEL=true` (GO du propriétaire), + réconciliation fraîche non BLOQUANTE pour ouvrir une position (se protéger — stop, vente — reste permis si Kraken est lisible et la position concorde). Achat/vente en limit maker au meilleur prix, replacés chaque heure ; passage en ordre immédiat après 12 h (achat) / 3 h (vente) — **délais opérationnels choisis par Claude, à valider pendant le micro-réel** (`GARDIEN_ACHAT_MAKER_HEURES`, `GARDIEN_VENTE_MAKER_HEURES`). Stop 12 ATR posé chez Kraken et remonté (retirer puis reposer). Enregistrement immédiat après chaque action. Portefeuille réel séparé (`gardien_portefeuille_reel.json`, enveloppe = `GARDIEN_CAPITAL_EUR`), page protégée `/gardien/portefeuille-reel?secret=…`. `/health` affiche `gardien_mode` |
| **Ordre-test RÉEL** | ✅ **25/11 13:48 UTC** : achat 14,85 € → stop posé/retiré → vente 14,85 € ; frais 0,80 % × 2 ; coût ≈ 0,24 € |
| **Ordre-test VALIDATION** | ✅ **25/11** : achat, stop et vente acceptés par Kraken (non exécutés) |
| **Notifications téléphone (ntfy)** | ✅ **actives depuis le 30/11** (testées). Code du 25/11 : `notify.py`. Activées si `NTFY_TOPIC` est réglé sur Render (sujet long et aléatoire = mot de passe). Envoyées : achat/vente réels, stop posé/remonté/exécuté, changement de signal, changement de verdict de réconciliation (OK/ATTENTION/BLOQUANT), erreurs, redémarrage en mode réel. Uniquement sur CHANGEMENT (pas toutes les heures), jamais bloquantes. Test : `/gardien/notif-test?secret=…` ; `/health` → `notifications_telephone` |
| **Gardien — étape 2** (horloge + journal) | **fait le 20/11** : vérification toutes les heures, `/gardien/journal` (30 derniers jours + vérifications) ; aucun ordre |
| **Variante rapide EMA10/30 en SIMULATION parallèle** (option A du 01/12) | **en ligne le 01/12** : 2e portefeuille fictif (100 €), mêmes règles et stop 12 ATR que le gardien, réglage 10/30 ; `/gardien/comparaison` ; notification « 🧪 » à chaque opération simulée ; aucun ordre réel ; désactivable (`GARDIEN_RAPIDE_ENABLED=false`) |
| **Panier GARDIEN + OR 50/50 en SIMULATION parallèle** (variante C, EXP21) | **code du 28/12** : `gardien_or.py` ; 3e portefeuille fictif (100 € : 50 € gardien BTC mêmes règles + 50 € PAXG au prix Kraken PAXG/EUR) ; rééquilibrage vérifié une fois par mois, seulement si la part de l'or sort de 40-60 % (choix du propriétaire, 28/12), frais 0,40 % par jambe ; `/gardien/or` + bloc dans `/gardien/comparaison` ; notification « 🪙 » à chaque rééquilibrage simulé ; aucun ordre réel ; désactivable (`GARDIEN_OR_ENABLED=false`) ; fichier `gardien_portefeuille_or.json` |
| Heikin Ashi | **affiché pour information** sur `/gardien/signal` depuis le 01/12 (aucune décision ; EXP09 + EXP13 : n'améliore pas le gardien) |
| Laboratoire de backtest | créé le 10/11 (`lab/`), première expérience faite |
| Persistance d'état / réconciliation Kraken | persistance ✅ (étape 4) ; **réconciliation codée le 22/11** : `/gardien/reconciliation?secret=…` (lecture seule, protégée par WEBHOOK_SECRET) compare ORION ↔ Kraken (position, euros de l'enveloppe, stop posé, ordres inconnus) → OK / ATTENTION / BLOQUANT. **Automatique depuis le 24/11** : au démarrage puis chaque heure (si clés présentes), résultat enregistré sur le disque, résumé sans montants dans `/health` et `/gardien/journal`. **Verrou** `gardien_real_orders_allowed()` : refuse tout ordre réel si simulation, pas de réconciliation, réconciliation > 2 h ou BLOQUANT — à appeler par les ordres réels de l'étape 7 (il n'y en a pas encore) |
| Anti-doublon persistant | à faire |
| Version de ccxt | **figée le 22/11 : `ccxt==4.5.93`** (test de cohérence) |
| `MAX_PRICE_DEVIATION_PCT` | variable présente, non branchée |
| Plan Render | **Starter** (7 $/mois, 0,5 CPU, 512 Mo) : pas de mise en veille — point résolu le 11/11 |
| Déploiement Render | automatique depuis `feature/orion-protocol-v1` (commit 11ff64e en ligne le 11/11 → correctif sizing déployé) |
| `TRAILING_ENABLED` sur Render | false — **voulu** : ancien circuit 15 min coupé. La protection du gardien réel est le stop 12 ATR posé chez Kraken (étape 5) |
| Réglages trailing sur Render (`TRAIL_*`) | restes de l'ancien circuit, inutilisés (à nettoyer un jour) |
| `RESTORE_ON_START` sur Render | false — concerne l'ancien circuit uniquement ; le gardien relit son état sur le disque `/var/data` |
| `render.yaml` du dépôt | ne reflète PAS les réglages réels de Render (fichier non utilisé) |
| Secrets (clés Kraken + WEBHOOK_SECRET) | exposés le 11/11 → **renouvelés le 11/11** (nouvelle clé « API NEXT GEN » sans droit de retrait, ancienne supprimée ; /health OK) |
| **Secrets — 25/11** | export `.env` partagé une 3e fois → clé Kraken + WEBHOOK_SECRET **renouvelés le 25/11** avant l'ordre-test réel ; ne plus jamais exporter le `.env` (capture avec valeurs masquées) |
| **Secrets — 20/11** | export `.env` de Render partagé dans la conversation → **clés renouvelées le 20/11** par le propriétaire : nouvelle clé Kraken « THE LAST ONE STANDING » (l'ancienne « API NEXT GEN » doit être supprimée) |
| `FEE_BUFFER_PCT` sur Render | 0,0015 (0,15 %), vérifié le 20/11 ; aucun `GARDIEN_*` réglé sur Render |
| Frais Kraken | **confirmés le 20/11** : palier 1 = 0,40 % maker / 0,80 % taker |
| Droits de la clé « THE LAST ONE STANDING » | **24/11** : Requête (fonds) ✅, consulter ordres ouverts/clôturés ✅, créer/modifier ✅, annuler ✅ ; retrait / adresses de retrait / dépôt ❌ (voulu). Solde Kraken ≈ 0,09 € |
| Alertes TradingView | aucune (forfait Basic = 0 alerte technique) ; indicateur « ORION Gardien v1.1 » en affichage seul |
| Ping `/health` chaque minute (Google Apps Script) | ancien maintien en éveil du plan gratuit ; inutile en Starter mais sans danger |

## 3. Ce que les données nous ont appris (résumé — détail dans LAB_JOURNAL)

- **15 minutes = perdant par construction** avec les frais Kraken : l'avantage brut par trade
  (0,01-0,1 %) est 10 à 80 fois plus petit que le coût d'un aller-retour (≈ 0,9 %).
- **Les sorties ORION actuelles** (trailing +0,4 % / 0,2 %) perdent ≈ 0,9 % par trade → à revoir.
- **Tendance en 4 h et 1 jour : rentable net** sur la période de contrôle 2024-2026,
  avec une perte maximale 2 à 2,5 fois plus faible que l'achat-conservation. Échantillon encore petit.
- **EXP02 (11/11) : le seul candidat robuste est le suivi de tendance EMA en JOURNALIER** — 100 % des réglages
  voisins positifs (97 % avec frais doublés), 0 % en 2022 quand le BTC fait -63 %. Le 4 h est fragile et sensible aux frais.
  Limite : ≈ 18 trades en 7 ans.
- **EXP03 (11/11) : règle candidate « ORION GARDIEN v1 »** — acheteur tant que EMA20>EMA50 et prix>EMA200 (journalier),
  vente quand EMA20<EMA50, stop de protection chez Kraken. Confirmée sur ETH/EUR (+40 % quand ETH fait -5 %).
  Au 10/11/2026 : conditions NON réunies (le gardien serait en euros).
- **EXP21 (13/12) : GARDIEN + OR 50/50 (variante C choisie par le propriétaire)** — perte max divisée par 2 (-17 à -24 % au lieu de -34 à -39 %),
  rendement équivalent depuis 2024 ; meilleur réglage : rééquilibrer si l'écart dépasse 10 points (3 critères ✅). Support : PAXG Kraken (fidèle à l'or).
  Avec 20 €, rééquilibrage impossible (minimum Kraken ≈ 4 €) → enveloppe ≥ 50-100 € nécessaire en réel.
- **EXP13 (01/12) : Heikin Ashi en système ou en sortie REJETÉ** — trop de changements de couleur (11-37 trades/an), 0 % des réglages
  meilleurs que le gardien. Affiché pour information sur /gardien/signal.
- **EXP12 (01/12) : famille rapide EMA10/30 + EMA200** — mieux sur BTC (contrôle +27 %/an, perte max -29 % contre +21 %/-34 %),
  3-4 achats/an au lieu de 2 ; mais moins bien sur ETH → non adoptée selon le critère. **Option A choisie le 01/12 : simulation en parallèle en ligne.**
- **EXP11 (30/11) : positions COT comme prudence REJETÉES** — sur BTC 2024-2026, le dosage divise le rendement par 2 (+10-12 %/an
  au lieu de +21 %) pour 4 points de perte max en moins ; le veto fait pire. Toutes les pistes en réserve sont testées.
- **EXP10 (30/11) : panier BTC+ETH+BNB avec les réglages réels NON ADOPTÉ** — bat BTC seul sur seulement 44 % (étude) / 50 % (contrôle)
  des réglages ; l'avantage d'EXP05 disparaît avec le stop 12 ATR et sans rééquilibrage. BNB/EUR peu liquide sur Kraken.
- **EXP09 (30/11) : indicateurs AEGIS (Heikin Ashi, Bollinger, MACD, Connors RSI) pour le jour d'entrée REJETÉS** — aucun n'améliore
  le gardien de façon fiable ; attendre un repli fait rater les débuts de tendance (BTC 2020-2023 : +30 %/an au lieu de +53 %).
- **EXP08 (30/11) : taille de position selon la volatilité NON ADOPTÉE** — la « cible de volatilité 40 % » fait un peu mieux sur BTC
  (perte max -30 % au lieu de -34 %, rendement +18,9 %/an au lieu de +20,9 %) mais échoue sur ETH 2020-2023. Candidat si l'enveloppe grossit.
- **EXP07 (30/11) : gardien baissier (vente à découvert) REJETÉ** — 0 % des réglages améliorés sur BTC et ETH ; contrôle BTC +9 %
  au lieu de +71 %, perte max -56 % au lieu de -34 %. Coût de marge Kraken BTC ≈ 22 %/an + rebonds violents. Le gardien reste en euros pendant les baisses.
- **EXP06 (20/11) : stop de protection** — un stop proche (3 ATR, -15 %) coûte du rendement ; le seuil -20 % fixe échoue sur ETH ;
  **suiveur 12 ATR** : coût nul sur BTC et ETH, limite un peu la pire perte en cas de panne serveur (-26 % au lieu de -33 %), mais
  ce bénéfice dépend de 1-2 krachs (non calibrable finement). Verrou anti-rachat : rejeté. Décision du propriétaire attendue.
- **EXP05 (20/11) : diversification** — BTC+ETH n'aide pas (trop corrélés) ; BTC+ETH+BNB aide un peu (perte max -30 % au lieu de -34 %).
  Gardien v1 = BTC seul ; panier BTC+ETH+BNB = variante v2 candidate. Ordres limit : +12 points vs market sur 2024-2026.
- **EXP04b (20/11) : le gardien est robuste sur BTC, ETH et BNB ; pas sur SOL/ADA/XRP/DOGE, ni EUR/USD, ni l'or.**
  Peur & Avidité et volatilité implicite : inutiles. Positions COT des fonds : réduisent la perte max mais coûtent du rendement
  sur BTC → non adopté, candidat à revoir. Piste suivante : diversification BTC + ETH (EXP05).
- **EXP04a (20/11) : le taux de financement (levier) n'améliore PAS le gardien** (rejeté, voir LAB_JOURNAL).
- **Frais Kraken Pro CONFIRMÉS (page officielle kraken.com/pro/fees, lue le 20/11/2026)** — spot, selon volume 30 j OU avoirs :
  palier 1 (0 $) **0,40 % maker / 0,80 % taker** · palier 2 (2,5 k$ de volume) 0,30 / 0,60 · palier 3 (10 k$ de volume ou 20 k$ d'avoirs)
  0,22 / 0,38 · palier 4 (25 k$ ou 50 k$ d'avoirs) 0,20 / 0,35. BTC/EUR et ETH/EUR ne sont pas dans les paires à remise.
  → Le gardien devra passer des **ordres limit (maker, 0,40 %)** plutôt que market (0,80 %). Moteur du labo réglé par défaut à 0,80 %.
  BNB/EUR existe sur Kraken.

## 4. Prochaine action (au 30/11/2026)

0. **Or (28/12) :** variante C choisie (13/12), rééquilibrage « si l'écart dépasse 10 points » choisi (28/12) → **simulation en parallèle en ligne** (`/gardien/or`, aucun ordre réel). En attente du propriétaire : (a) vérifier dans l'appli Kraken que PAXG s'achète en euros (MiCA) ; (b) montant (≥ 50-100 € pour que le rééquilibrage soit possible) ; (c) ⚠️ **avant le 01/01/2027 : formulaire fiscal DAC8 (résidence fiscale) dans l'appli Kraken, s'il y en a un** (sinon blocage possible du compte, donc du bot — veille du 27/12). Réel seulement avec son GO (fonction de versement + ordres PAXG à coder, Effort « Élevé »).
1. **Rien à faire au quotidien : laisser tourner.** Le gardien réel (20 €) est en euros et attend la tendance
   (BTC ≈ 54 800 € le 29/11 ; conditions d'achat ≈ +20 % plus haut). Le téléphone (ntfy) prévient de tout événement.
2. **Comparer pendant quelques mois** le gardien (EMA20/50) et la variante rapide simulée (EMA10/30) sur `/gardien/comparaison`,
   puis décision du propriétaire (garder, basculer, ou rien).
3. **Au premier cycle réel** (achat → stop chez Kraken → vente) : le vérifier ensemble, valider les délais maker 12 h / 3 h.
4. **Décision en attente du propriétaire (30/11) : augmenter l'enveloppe** (montant annoncé « prochainement »).
   ⚠️ Changer `GARDIEN_CAPITAL_EUR` sur Render NE SUFFIT PAS : le portefeuille réel (20 €) est mémorisé sur le disque
   (`gardien_portefeuille_reel.json`, chargé par `_gardien_live_portfolio()` dans app.py). Il faut une fonction de « versement »
   (seulement si le gardien est en euros sans ordre en cours, solde Kraken vérifié, journalisé + notification) → **GO du
   propriétaire requis** (circuit de l'argent réel). Rappel donné : 9 trades sur 16 perdants (-4 à -12 %), gain venu de quelques
   grandes tendances ; règle du montant = accepter d'en voir la moitié disparaître temporairement.
5. **Laboratoire :** pistes principales épuisées le 30/11 — « gardien baissier » **rejeté** (EXP07) ; taille selon la volatilité
   **non adoptée**, candidat « cible 40 % » (EXP08) ; indicateurs AEGIS **rejetés** (EXP09) ; panier BTC+ETH+BNB **non adopté** (EXP10).
   Positions COT comme prudence **rejetées** (EXP11). Le gardien BTC seul à 100 % est confirmé comme la meilleure configuration ;
   seul candidat gardé : « cible de volatilité 40 % » si l'enveloppe grossit.
6. Toutes les étapes du gardien (1 à 7) sont faites : voir le tableau ci-dessus et `docs/MEMORY_ORION_COMPLET.md`.

## 4bis. Reprendre dans une nouvelle conversation

Toute la mémoire est dans GitHub (ce fichier, `docs/LAB_JOURNAL.md`, `docs/veille/`, `CLAUDE.md`).
Pour reprendre : claude.ai/code → nouvelle session → dépôt `Abastacyber/tradingview-kraken-bot`,
branche `feature/orion-protocol-v1`, environnement `tradingview-kraken-bot` → écrire :
« Reprends le projet ORION : lis CLAUDE.md et docs/MEMORY_ORION.md, récupère la dernière veille, puis fais-moi le point. »

## 5. Règles permanentes

- Une seule modification technique à la fois, testée avant la suivante.
- Ne jamais passer LIVE sans décision GO explicite du propriétaire du projet.
- Ne jamais inventer un paramètre : le calibrer par les données.
- Ne jamais effacer une position de l'état si une vente réelle a échoué.
- Ne jamais écrire de secret dans un fichier.

## 6. Journal des mises à jour

- **01/01/2027** — « Ouvrir GARDIEN et MENHIR » (propriétaire). Passation `docs/memoires/MEMORY_ORION_GARDIEN_2027-01-01.md`.
  - Nouvelle conversation GARDIEN ouverte, car l'ancienne a été compactée.
  - Conversation **MENHIR** ouverte : portefeuille Trade Republic (PEA + compte-titres), branche `menhir`.
  - Bot vérifié : clôture du 31/12 à 46 866 €, EN EUROS. Panier or : première vérification mensuelle, aucun rééquilibrage (normal).
- **30/12/2026 (3)** — Demandes du propriétaire :
  - **THUNDER renommé THUNDER GOLD** : l'ancienne conversation est archivée (réversible). La nouvelle conversation « Projet ORION — THUNDER GOLD » travaille sur la branche `thunder-gold`, créée à partir de `orion-thunder`, dont l'historique est gardé.
  - **Journal du compte démo eToro** : `docs/thunder_gold/JOURNAL_DEMO_ETORO_OR.xlsx` (règles fixées avant, bilan automatique, point d'étape après 50 trades et 2 mois).
  - **Base commune des projets** : `docs/BASE_PROJETS.md` (AEGIS, ORION GARDIEN, ORION THUNDER GOLD, MENHIR), avec les liens entre projets et le registre des leçons.
  - **MENHIR** = uniquement la gestion du portefeuille compte-titres et PEA sur Trade Republic ; conversation à ouvrir. Aucune trace antérieure retrouvée.
  - **Nouvelle règle** : conversation compactée ou qui perd en qualité → passation et nouvelle conversation (ajoutée à `CLAUDE.md`).
  - Cette conversation GARDIEN a déjà été compactée : son remplacement est proposé au propriétaire.
- **30/12/2026 (2)** — Résultat THUNDER : EXP23 (`lab/results/EXP23_afyh_achat_tendance.md`, commit 9cda52c de `orion-thunder`). Script AFYH GOLD en achat seul + tendance journalière **REJETÉ**, 0 variante sur 8. La meilleure (1 h, règle du gardien) fait +10 % en 2024-26 mais −34 % en 2020-23, avec un plateau de 0 %. En 15 min, −72 à −86 %. À levier 10, 100 € → 8 à 19 €. Sur la même période 2024-26 : garder l'or +78 %, **gardien journalier sur l'or +68 % (perte max −22 %)**, ce qui conforte la variante C. Vérification Dukascopy impossible (accès coupé par le fournisseur). Recommandation : pas de day trading manuel de l'or en réel, compte démo eToro seulement pour s'entraîner.
- **30/12/2026** — Idée du propriétaire : day trading manuel de l'or sur eToro avec ses indicateurs (MACD, Bollinger, Heikin Ashi, Connors RSI = script AFYH GOLD). Rappel donné : EXP19 (script rejeté, -72 % à -99,9 %) et relevé eToro (achats +377 $, ventes à découvert -496 $). Avis : pas d'argent réel. **GO du propriétaire pour un test au labo dans THUNDER** : AFYH GOLD en achat seulement, avec un filtre de tendance journalière. Consigne envoyée à la conversation THUNDER ; numéro proposé EXP23, donc la piste take-profit du GARDIEN devient **EXP24**. Aucune modification du bot.
- **28/12/2026** — Veille du 27/12 récupérée (`docs/veille/VEILLE_2026-12-27.md` ; pas de veille enregistrée le 20/12) : pas de signal, BTC/EUR 46 083 € (26/12), achat ≈ 60 400 € (+31 %) ; **DAC8 : formulaire de résidence fiscale Kraken à vérifier avant le 01/01/2027** ; ccxt 4.5.98-99 sans intérêt (4.5.93 gardée). Bot vérifié : dernier déploiement cc6ed00 en ligne, EN EUROS. **Choix du propriétaire : rééquilibrage de l'or seulement si l'écart dépasse 10 points.** Panier SIMULÉ « gardien + or 50/50 » ajouté au bot (`gardien_or.py`, `/gardien/or`, 8 tests ; 113 tests PASS). Aucun ordre réel.
- **13/12/2026 (5)** — Message de THUNDER : EXP22 (`lab/results/EXP22_blockchain_gardien.md`, commit 2636377 de `orion-thunder`) : filtres de la blockchain Coin Metrics pour le gardien (MVRV > 2,75, achat si MVRV < 1, Hash Ribbons, réserves des plateformes) **tous REJETÉS** (0 à 19 % des réglages). MVRV du BTC à 0,93 le 12/12 (zone de capitulation, information seulement). Accès `community-api.coinmetrics.io` ajouté. **Esprit du projet précisé par le propriétaire : ne pas anticiper, RÉAGIR vite sur confirmation, avec stop-loss et take-profit pour sécuriser.** Le take-profit n'a jamais été testé sur le gardien → piste de labo. Prochaine expérience GARDIEN : **EXP23** (→ EXP24 depuis le 30/12, EXP23 = test THUNDER AFYH GOLD achat seul).
- **13/12/2026 (4)** — Message de THUNDER (accord du propriétaire) : (a) pistes « hors prix » à tester au labo GARDIEN, une à la fois, critères fixés avant : blockchain (MVRV, réserves des plateformes), flux des ETF bitcoin, taux réels et dollar, liquidité mondiale, régime de volatilité ; (b) côté THUNDER, `lab/results/EXP21_or_taux_dollar.md` (commit 6495235 de `orion-thunder`) : taux réels et dollar comme filtre pour l'or **REJETÉS** (garder l'or fait mieux) → renforce la variante C. ⚠️ Deux « EXP21 » existent (GARDIEN : or 50/50 ; THUNDER : or taux/dollar) : la prochaine expérience GARDIEN sera EXP22. (c) Souhait du propriétaire : raisonner sur l'architecture actuelle, les essais eToro/Kraken passés servent d'information.
- **13/12/2026 (3)** — Conversation GARDIEN ouverte depuis THUNDER. Veille du 13/12 récupérée (`docs/veille/VEILLE_2026-12-13.md`) : pas de signal, BTC/EUR 44 186 € (12/12), achat seulement au-dessus de ≈ 63 000 € ; maintenance Kraken du système d'ordres le 14/12 10-11 h UTC (ordres permis) ; ccxt 4.5.97 sans impact (4.5.93 conservée). Point fait au propriétaire sur l'or (C ou D, PAXG, montant, étapes). Aucune modification du bot. En attente : choix du rééquilibrage, vérification PAXG dans l'appli Kraken, montant.
- **13/12/2026 (2)** — **ORION THUNDER mis en pause par le propriétaire** (aucune stratégie rapide rentable net de frais : EXP14-EXP20 de la branche `orion-thunder`, relevé eToro). Retour au GARDIEN ; priorité : l'or en détention longue (EXP21). EXP du GARDIEN renuméroté EXP21 (EXP20 = gardien baissier sur perpétuels, côté THUNDER, rejeté).
- **13/12/2026** — Passation THUNDER → GARDIEN : l'or en détention longue. **Le propriétaire choisit la variante C (50/50 gardien + or).** EXP21 en conditions réelles : protection ✅ ; recommandation : rééquilibrage si écart > 10 points. Prochaine étape proposée : simulation en parallèle dans le bot (aucun ordre réel).
- **11/12/2026 (2)** — Nom et GO du propriétaire : sous-projet **ORION THUNDER** (bot rapide, frais bas) lancé dans une conversation séparée, branche `orion-thunder` (jamais déployée). Nouvelle règle : mémoire datée par sous-projet à chaque fin de conversation (`docs/memoires/`).
- **11/12/2026** — Veille du 06/12 récupérée (`docs/veille/VEILLE_2026-12-06.md`). BTC/EUR : plus bas 39 888 € (clôture 05/12), 43 582 € le 10/12. Bot vérifié : ticks réguliers, EN EUROS, 20 € intacts. En attente du propriétaire : projet PULSAR (GO phases 0-1, nom, capital), versement, alerte « mouvement de marché ».
- **04/12/2026** — Krach du 03/12 : BTC/EUR 54 287 € → 48 821 € (-10 % en un jour), 47 476 € le 04/12, -54 % depuis le plus haut (106 276 € le 06/10/2025). Causes rapportées : sorties des ETF (≈ 6 Md$ en novembre), 1,8 Md$ de liquidations, Fed (8-9/12), alerte « quantique ».
  Le gardien (réel 20 € et simulé) est en euros depuis le 06/11 (sortie à 67 989 €) → chute de ≈ -30 % évitée. Variante rapide aussi en euros. Conditions d'achat : prix > EMA200 ≈ 64 774 € (≈ +36 %). Projet « ORION PULSAR » (trading rapide, frais bas) proposé, décision du propriétaire en attente.
- **01/12/2026 (2)** — Option A : variante rapide EMA10/30 en simulation parallèle + `/gardien/comparaison` ; Heikin Ashi affiché sur /gardien/signal ; EXP13 Heikin Ashi (système/sortie) rejeté. 111 tests.
- **01/12/2026** — EXP12 règles rapides EMA10/30 : meilleures sur BTC, pas sur ETH → non adoptées ; simulation en parallèle proposée. Pas de versement supplémentaire (décision du propriétaire).
- **30/11/2026 (9)** — Le propriétaire envisage d'augmenter l'enveloppe (montant à venir). Fonction « versement » nécessaire (GO requis).
- **30/11/2026 (8)** — Analyse « pourquoi aucun achat » (LAB_JOURNAL) : marché -29 % en 60 j, toutes les règles de tendance (même très rapides) sont vendeuses ; levier/dérivés déconseillés ; exécution réelle déjà validée le 25/11.
- **30/11/2026 (7)** — EXP11 positions COT comme prudence : rejetées. Toutes les pistes du laboratoire en réserve sont testées ; bot réel inchangé.
- **30/11/2026 (6)** — EXP10 panier BTC+ETH+BNB (réglages réels) : non adopté. Gardien BTC seul confirmé. Bot réel inchangé.
- **30/11/2026 (5)** — EXP09 indicateurs AEGIS pour l'entrée : rejetés. Bot réel inchangé.
- **30/11/2026 (4)** — EXP08 taille de position selon la volatilité : non adoptée (candidat « cible 40 % » gardé). Bot réel inchangé.
- **30/11/2026 (3)** — Vérification des journaux Render (lecture seule) : bougie du 29/11 enregistrée, aucune erreur. EXP07 « gardien baissier » : rejeté. Lignes périmées du tableau d'état et « Prochaine action » corrigées (étapes 1-7 faites, mode réel).
- **30/11/2026 (2)** — Journaux Render vérifiés par Claude (lecture seule) : bougies lues chaque nuit, aucune erreur, réconciliation OK depuis le 25/11.
  `docs/MEMORY_ORION_COMPLET.md` entièrement réécrite (version 30/11, mode réel).
- **30/11/2026** — Veille du 29/11 récupérée (`docs/veille/VEILLE_2026-11-29.md`) : BTC 54 271 € le 28/11, gardien en euros, ≈ +22 % pour un achat,
  « croix de la mort » (EMA50 < EMA200) le 22/11 ; frais Kraken inchangés ; ccxt 4.5.94 sortie (on reste en 4.5.93) ; Sénat a rejeté les amendements crypto (vote final 9/12).
  Récap au propriétaire. **Notifications ntfy ACTIVES** (application Android installée, NTFY_TOPIC réglé ; notification de démarrage reçue).
  Premier nom de sujet trop court → remplacé le jour même par un nom long et aléatoire (jamais écrit dans le dépôt).
- **25/11/2026 (10)** — **Notifications ntfy** ajoutées (accord du propriétaire). Reste : installer l'application ntfy et régler `NTFY_TOPIC` sur Render. 105 tests.
- **25/11/2026 (9)** — Alertes TradingView impossibles (forfait Basic : 0 alerte technique). À la place : (1) la veille hebdomadaire (dimanche 19h36,
  notification téléphone) signale désormais en tête « ⚠ SIGNAL D'ACHAT PROCHE OU ACTIF » si les conditions sont à moins de 5 % ; (2) tâche programmée
  « Rappel ORION : alerte TradingView et point gardien » (`trig_01QmCxQtv1ZUphsgCVjyQowt`) le **15/01/2027 à 10h** (Paris), notification téléphone.
- **25/11/2026 (8)** — **Pine « ORION Gardien v1.1 » installé** sur TradingView par le propriétaire (BTCEUR Kraken). Version sécurisée : n'affiche
  rien hors bougies d'1 jour (confusion 1m/5m évitée). Tableau en 1D : EN EUROS, 21,2 % à monter, cohérent avec ORION. Reste : alertes « une fois par clôture ».
- **25/11/2026 (7)** — Anciens scripts TradingView relus : « Scalp Suiveur — KR Scalping v3.1 » (BTC/EUR, 15 min, EMA9/21+RSI+BB, webhooks vers Render)
  = obsolète (perdant net de frais, EXP01 ; webhooks ignorés depuis le 20/11) et contient un ANCIEN mot de passe webhook en clair (plus valable sur Render) ;
  « AFYH GOLD » (XAUUSD, eToro levier 20, signaux manuels) = projet séparé. Le document « TV_Render_Phemex_BusinessPlan » est en fait un ancien app.py.
  TradingView refuse d'ajouter un indicateur (limite du forfait probable) → remplacer le Scalp Suiveur par « ORION Gardien v1 ». Copies supprimées du conteneur.
- **25/11/2026 (6)** — Pine Script « ORION Gardien v1 » écrit (`tradingview/orion_gardien_v1.pine`) : affichage des EMA, achats/ventes/stop et alertes
  de notification (aucun ordre, aucun webhook). Non compilé côté Claude (pas de compilateur Pine) : à vérifier par le propriétaire dans TradingView.
- **25/11/2026 (5)** — **GO du propriétaire : gardien RÉEL activé** (16:24 UTC). /health : mode RÉEL, réconciliation OK, ordres autorisés.
  Mesure (2020→2026) : depuis un état « en euros et prix ≥ 15 % sous l'EMA200 » (aujourd'hui −17 %), attente avant le prochain achat :
  min 9 j, **médiane 140 j**, quartiles 60-190 j, max 273 j. Gardien investi 52 % du temps, 2,7 achats/an. ETH et BNB aussi en euros.
  Inquiétude du propriétaire sur la faible fréquence (habitué au scalping) → pistes labo proposées : gardien « baissier » (vente à découvert), taille selon volatilité.
- **25/11/2026 (4)** — **Décision du propriétaire : option A, enveloppe réelle de 20 €** (sans nouveau dépôt, ≈ 21,32 € sur Kraken).
  Activation = GO du propriétaire en réglant sur Render : GARDIEN_CAPITAL_EUR=20, GARDIEN_REEL=true, DRY_RUN=false (et GARDIEN_ORDRE_TEST_AUTORISE=false).
- **25/11/2026 (3)** — Clé Kraken et WEBHOOK_SECRET renouvelés. Validation OK (13:41 UTC). **ORDRE-TEST RÉEL RÉUSSI (13:48 UTC)** : achat 0,00027884 BTC
  pour 14,85 € (limit au ask +0,2 % → exécuté au prix du carnet ≈ 53 256 €), stop posé chez Kraken puis retiré, vente 14,85 € ; frais 0,11879 € × 2
  = **0,80 % taker confirmé en réel**, coût total ≈ 0,24 €. Chaîne complète ORION → Kraken validée avec de l'argent réel.
- **25/11/2026 (2)** — Dépôt ≈ 21,56 € sur Kraken et `GARDIEN_ORDRE_TEST_AUTORISE=true` réglé. **Mais l'export `.env` de Render a de nouveau été partagé**
  (clé « THE LAST ONE STANDING » avec droits d'ordres + WEBHOOK_SECRET) → **ordre-test réel SUSPENDU** jusqu'au renouvellement de la clé Kraken et du mot de passe.
  Constat : WEBHOOK_SECRET contient toujours le TEXTE de la commande PowerShell (la commande n'a jamais été exécutée). Fichiers supprimés du conteneur de Claude.
- **25/11/2026** — Nouveau WEBHOOK_SECRET réglé par le propriétaire. **Ordre-test en VALIDATION : OK** (12:10 UTC) : Kraken accepte l'achat limit
  (0,00027808 BTC à 53 512,7 € ≈ 14,88 € + frais ≤ 15 €), le stop-loss et la vente, sans exécution. Note : la validation Kraken n'a pas contrôlé les fonds
  (0,09 € sur le compte) → les fonds seront vérifiés par l'ordre-test réel. Prochaine étape : dépôt ≈ 20 € + GARDIEN_ORDRE_TEST_AUTORISE=true (GO).
- **24/11/2026 (3)** — **Ordres automatiques du gardien branchés**, verrouillés (DRY_RUN=false ET GARDIEN_REEL=true). Aucun ordre réel tant que le propriétaire ne règle pas les deux. 98 tests.
- **24/11/2026 (2)** — « Requête » coché par le propriétaire. Cause en clair sur `/health`. **Ordre-test** préparé (validation sans argent ; réel verrouillé). 85 tests.
  Délai annoncé au propriétaire pour un premier vrai ordre : 1 à 2 semaines avec l'ordre-test ; les achats du gardien dépendent ensuite du marché.
- **24/11/2026** — Récap au propriétaire. **Réconciliation automatique** (démarrage + chaque heure) et verrou des ordres réels. Signal au 23/11 : EN EUROS (56 125 €). 74 tests.
- **22/11/2026 (4)** — ccxt figé à 4.5.93. **Réconciliation Kraken** (lecture seule) : `/gardien/reconciliation`. Nécessite les droits « Requête des fonds » et
  « Requête des ordres ouverts et des transactions » sur la clé. 71 tests.
- **22/11/2026 (3)** — Essais vérifiés en ligne par le propriétaire (le rejeu 2024→aujourd'hui retrouve la vraie sortie du 06/11 à 67 989 €).
  Correctif : jours de panne affichés exactement. Nouvelle page `/gardien/essai/page`. 58 tests.
- **22/11/2026 (2)** — Étape 5 en ligne. **Étape 6 : mode d'essai** `/gardien/essai` (rejeu du vrai code sur une période passée, panne simulable).
  Mai 2021 : vente sur signal le 13/05 (-18 % sur le trade, acheter-garder -32 % sur la période) ; panne de 7 jours → vente retardée, -6 points ;
  le stop 12 ATR ne se déclenche pas (trop large en 2021, ≈ 58 % sous le plus haut) — conforme à EXP06. 57 tests.
- **22/11/2026** — Option A choisie (stop suiveur 12 ATR). **Étape 5 codée en simulation** + rejeu historique du vrai code du bot sur 2020-2026 :
  mêmes trades que le labo. Veille du 22/11 récupérée (`docs/veille/VEILLE_2026-11-22.md`) : BTC 54 887 € le 21/11, gardien en euros,
  frais inchangés ; à faire avant LIVE : **fixer la version de ccxt** dans `requirements.txt`.
- **20/11/2026 (12)** — EXP06 stop de protection (voir LAB_JOURNAL) : proposition suiveur 12 ATR, décision du propriétaire attendue avant l'étape 5.
- **20/11/2026 (11)** — Contrôle du propriétaire : `/gardien/journal` affichait 0 vérification alors que l'horloge tourne. Cause probable : l'horloge tourne dans un autre processus gunicorn que celui qui répond aux pages (mémoire vive non partagée). Correctif : la page relit le fichier du disque. 35 tests (34 PASS, 1 ignoré).
- **20/11/2026 (10)** — **Étape 4 validée en ligne** : disque `/var/data` ajouté, `/health` → `gardien_stockage_durable: true`, `creds_ok: true`. Prochaine étape Claude : étape 5 (stop de protection chez Kraken).
- **20/11/2026 (9)** — Réglages Render relus (export `.env` partagé → clés renouvelées : nouvelle clé Kraken « THE LAST ONE STANDING »). GO du propriétaire pour mettre l'étape 4 en ligne (fusion dans `feature/orion-protocol-v1`). Disque `/var/data` en cours d'ajout.
- **20/11/2026 (8)** — Reprise en nouvelle session : aucune nouvelle veille (prochaine le 22/11) ; signal au 19/11 toujours EN EUROS.
  Mémoire complète corrigée (`docs/MEMORY_ORION_COMPLET.md`). Étape 4 : **disque persistant Render choisi** par le propriétaire ;
  code fait et testé (34 tests). Reste : ajout du disque sur Render par le propriétaire.
- **11/11/2026** — Explication des rôles TradingView / Render / GitHub / Kraken (section 2bis). Point à vérifier ajouté : mise en veille du plan gratuit Render.
- **20/11/2026 (7)** — Document de reprise complet `docs/MEMORY_ORION_COMPLET.md` remis au propriétaire.
- **20/11/2026 (6)** — Gardien étape 3 : portefeuille simulé + `/gardien/portefeuille`. Webhook BUY/SELL TradingView désactivé (gardien seul décideur).
  Alertes TradingView de l'ancien Pine 15 min à mettre en pause par le propriétaire.
- **20/11/2026 (5)** — Gardien étape 2 (horloge horaire + `/gardien/journal`). EXP05 diversification (voir LAB_JOURNAL).
- **20/11/2026 (4)** — Frais Kraken confirmés sur la page officielle (0,40 % maker / 0,80 % taker au palier 1). Labo par défaut à 0,80 %.
- **20/11/2026 (3)** — EXP04b : autres marchés + Peur & Avidité, COT, volatilité implicite (voir LAB_JOURNAL). Correction affichage € sur /gardien/signal.
- **20/11/2026 (2)** — EXP04a : taux de financement testé comme veto / dosage / sortie → rejeté (n'apporte rien).
  Moteur du labo : investissement partiel possible (paramètre size).
- **20/11/2026** — Option 1 décidée. Gardien étape 1 : `gardien.py` + `/gardien/signal` (lecture seule, 16 tests dont parité labo).
  Signal au 19/11 : EN EUROS (clôture 56 468 €, sous EMA20/50/200), dernier changement le 06/11.
- **18/11/2026** — Veille du 15/11 récupérée (`docs/veille/VEILLE_2026-11-15.md`) : BTC -12 % en 4 jours (58 293 € le 14/11),
  régime baissier, gardien en euros (aurait évité la chute) ; frais 0,40/0,80 % quasi confirmés. La veille automatique
  ne peut pas écrire sur GitHub → corrigée : elle rend son rapport dans sa session, récupéré à chaque séance (CLAUDE.md).
  Procédure « nouvelle conversation » ajoutée (section 4bis). Clôture du 17/11 : 59 026 €, toujours en euros.
- **11/11/2026 (5)** — Voie A décidée (gardien journalier). EXP03 : entrée « état » robuste sur BTC et ETH. Signal actuel : en euros.
- **11/11/2026 (4)** — EXP02 robustesse : tendance EMA journalière robuste, 4 h fragile (voir LAB_JOURNAL).
- **11/11/2026 (3)** — Secrets renouvelés (clé Kraken + WEBHOOK_SECRET). Test DRY_RUN réel du correctif sizing : PASS.
- **11/11/2026 (2)** — Réglages réels Render analysés : plan Starter (pas de veille), déploiement auto confirmé, TRAILING_ENABLED=false, trailing très serré, RESTORE_ON_START=false. Secrets exposés → renouvellement demandé.
- **10/11/2026** — Laboratoire de backtest créé (données BTC/EUR 2020-2026, moteur avec frais/glissement,
  4 tests). EXP01 : le 15 min est perdant net de frais, la tendance 4 h / 1 j est positive.
  `render.yaml` sécurisé (DRY_RUN=true). Découverte : frais Kraken possiblement doublés (à confirmer).
  Mise en place de la veille hebdomadaire automatique et des consignes permanentes (`CLAUDE.md`).
- **09/11/2026** — Accès GitHub de Claude activé ; correctif sizing DRY_RUN poussé.
- **07/11/2026** — Reprise du projet par Claude. Diagnostic du bug sizing (solde Kraken réel ≈ 2 €
  utilisé en DRY_RUN), correctif + 4 premiers tests automatiques. Alerte `render.yaml`.
- **22/08/2026** — Dernier point d'arrêt précédent (mémoire sur Drive : `MEMORY_ORION_2026-08-22.md`).
