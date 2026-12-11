# ORION — MÉMOIRE COMPLÈTE DU PROJET

**Version : 30/11/2026** · **Statut : GARDIEN EN MODE RÉEL depuis le 25/11/2026 (enveloppe 20 €) — en euros, en attente du signal d'achat**

Ce document rassemble tout ce qu'il faut savoir pour reprendre ORION, avec n'importe quel assistant ou seul.
La mémoire vivante `docs/MEMORY_ORION.md` (mise à jour à chaque séance) fait foi en cas d'écart.
**Aucun secret n'est écrit ici** (ni clé API, ni mot de passe, ni nom de sujet ntfy) **et il ne faut jamais en ajouter.**

---

## 0. Reprendre en 30 secondes

1. Aller sur **claude.ai/code** → **nouvelle session**.
2. Choisir le dépôt **Abastacyber/tradingview-kraken-bot**, la branche **feature/orion-protocol-v1**, l'environnement **tradingview-kraken-bot**.
3. Écrire :
   > Reprends le projet ORION : lis CLAUDE.md et docs/MEMORY_ORION.md, récupère la dernière veille, puis fais-moi le point.

**Situation au 30/11/2026 :** tout fonctionne, rien à faire au quotidien. Le gardien attend une tendance haussière
(BTC ≈ 54 800 €, il faudrait un retour durable au-dessus d'≈ 66 000 €, soit ≈ +20 %). Le téléphone prévient de tout événement.

**Contrôle en 10 secondes :** ouvrir https://tv-krkn-bot-v2.onrender.com/health et vérifier :
`gardien_mode` = « RÉEL » · `gardien_reconciliation.verdict` = « OK » · `verifie_a_utc` de moins d'1 heure · `notifications_telephone` = true.

---

## 1. Le but du projet

Un **bot de trading personnel**, conçu de A à Z avec et pour son propriétaire : **autonome**, **intelligent**, **rentable net de frais**, qui s'améliore en continu.

- **Pas de copy trading** : on s'inspire de ce qui a fait ses preuves, on construit le nôtre.
- Toute idée passe d'abord par le **laboratoire de backtest** (données réelles, frais compris) : on garde ce qui tient, on jette le reste.
- Le propriétaire (Antoine) connaît le trading et est **débutant en informatique** : tout expliquer simplement, en français ; il décide des choix importants (stratégie, argent, passage en réel).

### Philosophie (Bible ORION)

- **Le capital avant le profit** ; le **net** avant le brut.
- **La qualité des trades avant leur nombre**, sans excès de filtres.
- **Mesurer avant de modifier** ; une seule modification technique à la fois, testée.
- **Journaliser** les trades, les refus et les décisions.
- Validation, décision, gestion du risque et exécution sont des étapes séparées.
- Ne jamais exposer un secret. Toujours simuler avant le réel.

---

## 2. Historique

| Période | Étape |
|---|---|
| Avant 2025 | Indicateur TradingView d'aide au trading manuel (surtout l'or, XAUUSD) |
| PROJECT AEGIS | Confirmations multiples (MACD, Connors RSI, Bollinger, Heikin Ashi, ATR), score long/short, stop ATR, objectifs 1R/2R, break-even, stop suiveur |
| Ancien bot Kraken (2025) | Vrais ordres en scalping. **Leçon fondatrice : les frais (~0,8 % par aller-retour) mangeaient toute la performance** |
| ORION (août 2026) | Serveur Flask sur Render, alertes TradingView « orion-v1 » (Pine « Scalp Suiveur v3.1 », 15 min), Bible ORION (22 parties, Google Drive) |
| 22/08/2026 | Arrêt : bug de taille d'ordre en simulation |
| 07 → 25/11/2026 | Reprise avec Claude : correctifs, laboratoire (6 expériences), abandon du scalping (perdant net de frais), **gardien journalier**, étapes 1 à 7 |
| **25/11/2026** | **Ordre-test réel réussi, puis GARDIEN EN RÉEL** (enveloppe 20 €) |
| 30/11/2026 | Notifications téléphone actives ; vérification des journaux : tout fonctionne |

Documents historiques : Google Drive, dossier **Projet ORION / PROJET ORION V1 / PROJECT ORION BIBLE**.

---

## 3. Comment fonctionne ORION

### Les acteurs

| Outil | Rôle | Qui le gère |
|---|---|---|
| **Kraken** | Le courtier : donne les prix, détient l'argent, exécute les ordres, garde le stop de protection | Le propriétaire (argent, clé API) |
| **Render** | L'ordinateur en ligne, allumé 24h/24, qui fait tourner ORION (`app.py`) | Le propriétaire (réglages), rarement |
| **GitHub** | Le classeur officiel du code, de la mémoire et de l'historique ; Render s'y met à jour tout seul | Claude |
| **ntfy** (application Android) | Reçoit les notifications d'ORION sur le téléphone | Le propriétaire |
| **TradingView** | **Affichage uniquement** (indicateur « ORION Gardien v1.1 »). Ne décide rien, n'envoie rien à ORION | Le propriétaire |
| **Laboratoire** (`lab/`) | Banc d'essai des stratégies. Ne touche jamais au bot ni à Kraken | Claude |

### La chaîne des informations (hiérarchie)

```
   KRAKEN (prix + votre argent)                 ← SOURCE DE VÉRITÉ
        │  1. bougies journalières BTC/EUR (lues toutes les heures)
        ▼
   ORION sur Render                             ← LE SEUL DÉCIDEUR
        │  2. calcule le signal (EMA 20/50/200, journalier)
        │  3. vérifie le compte Kraken (réconciliation) — si BLOQUANT : n'achète pas
        │  4. si le signal le dit et que tout concorde : passe l'ordre
        ▼
   KRAKEN exécute l'ordre + garde le stop de protection (agit même si ORION est arrêté)
        │
        ├──► TÉLÉPHONE (ntfy) : achat, vente, stop, signal, problème
        └──► propriétaire : /health, veille du dimanche, rappel du 15/01/2027

   TradingView : affichage seul, HORS de la chaîne.  GitHub : jamais sur le chemin d'une décision.
```

**En cas de désaccord :** Kraken l'emporte sur la mémoire d'ORION (la réconciliation bloque les achats et notifie) ;
le signal d'ORION l'emporte sur l'affichage TradingView.

### Infrastructure

| Élément | Valeur |
|---|---|
| Service Render | « TV-KRKN-Bot-V2 > ORION PROJECT 0.5 » (id `srv-d42uasqdbo4c73ccisj0`, espace « Antoine's workspace »), plan **Starter** (7 $/mois, sans mise en veille) |
| Disque persistant | `/var/data`, 1 Go (≈ 0,25 $/mois) : portefeuilles, journal, réconciliation, état des notifications |
| Adresse | https://tv-krkn-bot-v2.onrender.com |
| Déploiement | Automatique depuis GitHub, branche **`feature/orion-protocol-v1`** (chaque envoi = redémarrage d'≈ 30 s, sans danger : tout est sur le disque et les heures manquées sont rattrapées) |
| Démarrage | gunicorn, 1 processus (`gunicorn.conf.py`) |
| Dépôt | github.com/Abastacyber/tradingview-kraken-bot (public). Branche de travail de Claude : `claude/youthful-maxwell-7nphz8`. Autres : `main`, `develop`, `archive/orion-v0.9-legacy`, `orion-veille` |
| Clé API Kraken | Nouvelle clé créée le **25/11/2026** (après exposition de la précédente). Droits : Requête (fonds), consulter ordres ouverts et clôturés, créer/modifier, annuler. **Sans** retrait, dépôt ni adresses de retrait |
| Solde Kraken | ≈ 21,32 € (après l'ordre-test du 25/11) ; enveloppe du gardien : **20 €** |
| Surveillance externe | Google Apps Script (appelle `/health` chaque minute) + UptimeRobot (vérifie le site ; peut envoyer un e-mail si le site ne répond plus — à vérifier dans ses réglages) |

### Les pages (navigateur)

**Sans mot de passe** (aucun montant sensible) :

| Adresse | Contenu |
|---|---|
| `/health` | État général : mode (RÉEL/simulation), clé reconnue, réconciliation (verdict + heure), ordres autorisés, stockage durable, notifications |
| `/gardien/signal` | Signal du jour : prix, EMA20/50/200, position théorique, ce qu'il manque pour acheter |
| `/gardien/journal` | Décisions des 30 derniers jours + vérifications horaires + résumé de réconciliation |
| `/gardien/comparaison` | Gardien simulé (EMA20/50) **contre** variante rapide simulée (EMA10/30), en direct (option A, 01/12) |
| `/gardien/portefeuille` | Portefeuille **simulé** (100 € fictifs, tourne en parallèle pour comparaison) |
| `/gardien/essai/page` | **Mode d'essai** lisible : rejoue le vrai code sur une période passée (raccourcis mai 2021, 2022, 2024→), graphique gardien vs BTC |
| `/gardien/essai?debut=AAAA-MM-JJ&fin=…` | Même chose en données brutes ; options `panne_debut`, `panne_jours`, `stop_atr`, `capital` |

**Avec mot de passe** `?secret=…` (= `WEBHOOK_SECRET` de Render ; préparer l'adresse dans le Bloc-notes, ne jamais partager l'adresse complète) :

| Adresse | Contenu |
|---|---|
| `/gardien/portefeuille-reel?secret=…` | **Portefeuille RÉEL** : euros, BTC, position, stop, ordre en cours, opérations, événements |
| `/gardien/reconciliation?secret=…` | Réconciliation détaillée ORION ↔ Kraken (soldes) ; `&derniere=1` = dernière vérification sans interroger Kraken |
| `/gardien/ordre-test?secret=…` | Ordre-test : VALIDATION par défaut (aucun argent) ; réel (`&mode=reel&confirmer=OUI`, ≤ 20 €) seulement si `GARDIEN_ORDRE_TEST_AUTORISE=true` |
| `/gardien/notif-test?secret=…` | Envoie une notification d'essai sur le téléphone |

---

## 4. La stratégie : « ORION GARDIEN v1 »

Décisions du propriétaire : **11/11/2026** voie A (gardien de tendance journalier) · **20/11/2026** ORION calcule lui-même le signal (TradingView = deuxième avis) ·
**22/11/2026** stop suiveur 12 ATR (option A) · **25/11/2026** passage en réel avec 20 € (option A).

### La règle

- **Données :** bougies **journalières** BTC/EUR de Kraken, clôturées (clôture 00:00 UTC).
- **Achat :** EMA20 > EMA50 **et** clôture > EMA200. **Vente :** EMA20 < EMA50. Entre les deux : on garde.
- **Pas d'achat de rattrapage :** on n'achète que si les conditions sont réunies **ce jour-là**.
- **Exécution réelle :** ordre **limit** au meilleur prix du carnet (maker, 0,40 %), replacé chaque heure s'il n'est pas exécuté ;
  après **12 h** (achat) / **3 h** (vente) → ordre immédiat (taker, 0,80 %). *Ces délais sont des choix opérationnels de Claude, à valider pendant le micro-réel.*
- **Stop de protection** posé **chez Kraken** : plus haut depuis l'achat − **12 × ATR14**, remonté chaque jour, jamais redescendu.
  Assurance contre un krach ou une panne prolongée (≈ 35 à 50 % sous le plus haut), **pas** l'outil de sortie normal. Pas de verrou après un stop (rachat le lendemain si les conditions sont réunies).
- **Enveloppe :** le bot n'utilise que **`GARDIEN_CAPITAL_EUR`** (20 €), jamais tout le solde.
- **Rythme :** ≈ 2,7 achats/an, investi ≈ 52 % du temps (2020→2026). De longues périodes en euros sont **normales** (record : 10 mois, oct. 2025 → août 2026).

### État du signal (30/11/2026)

- Dernière sortie : **06/11/2026 à 67 989 €** (chute évitée).
- Clôture du 29/11 : **54 839 €** · EMA20 58 085 · EMA50 63 111 · EMA200 65 245 → **EN EUROS**, ≈ **19 %** sous l'EMA200.
- « Croix de la mort » (EMA50 < EMA200) depuis le 22/11 (pas une règle du gardien).
- **Délai historique** depuis une situation comparable (en euros, prix ≥ 15 % sous l'EMA200) : min 9 j, **médiane 140 j**, quartiles 60-190 j, max 273 j
  → achat probable entre février et mai 2027, sans garantie.

---

## 5. Les frais Kraken (officiels ; confirmés en réel le 25/11/2026)

Palier selon le volume sur 30 jours **ou** les avoirs chez Kraken (le plus favorable s'applique) :

| Palier | Condition | Limit (maker) | Immédiat (taker) |
|---|---|---|---|
| **1 (actuel)** | dès 0 $ | **0,40 %** | **0,80 %** |
| 2 | 2 500 $ de volume | 0,30 % | 0,60 % |
| 3 | 10 000 $ de volume ou 20 000 $ d'avoirs | 0,22 % | 0,38 % |
| 4 | 25 000 $ de volume ou 50 000 $ d'avoirs | 0,20 % | 0,35 % |

- Hausse du **9 juillet 2026** (avant : 0,25 % / 0,40 %). BTC/EUR et ETH/EUR sans remise.
- Minimums BTC/EUR : 0,00006 BTC et 0,45 € par ordre ; pas de prix 0,1 €.
- **Constat réel du 25/11 :** aller-retour immédiat de 15 € = 0,11879 € × 2 de frais (0,80 %), coût total 0,24 €. Le scalping est donc perdant par construction.

---

## 6. Ce que le laboratoire a appris (détail : `docs/LAB_JOURNAL.md`)

Données : 7 ans de BTC/EUR (2020 → 2026) + ETH, BNB, SOL, XRP, ADA, DOGE, EUR/USD, or (PAXG). Méthode : étude 2020-2023, contrôle 2024-2026,
hypothèses écrites **avant** les tests, 16 réglages voisins, frais et glissement toujours inclus.

| Expérience | Question | Réponse |
|---|---|---|
| EXP01 (10/11) | Quel horizon bat les frais ? | **15 min perdant par construction** (avantage 0,01-0,1 % vs ≈ 0,9 % de coût) ; tendance 4 h / 1 j rentable |
| EXP02 (11/11) | Robuste ou chance ? | **EMA journalier robuste** (100 % des réglages voisins gagnants, 0 % en 2022 quand le BTC fait −63 %) ; 4 h fragile |
| EXP03 (11/11) | Entrée, sortie, autre marché ? | Entrée « état » > croisement ; confirmé sur ETH ; stop suiveur serré nuisible |
| EXP04a (20/11) | Taux de financement ? | Inutile, rejeté |
| EXP04b (20/11) | Autres marchés, indicateurs « pros » ? | Robuste sur BTC, ETH, BNB ; pas sur SOL/ADA/XRP/DOGE/EUR-USD/or. Peur & Avidité, volatilité implicite inutiles ; COT en réserve |
| EXP05 (20/11) | Diversifier ? | BTC+ETH n'aide pas (corrélation 0,81) ; BTC+ETH+BNB aide un peu (pire baisse −30 % vs −34 %) ; limit ≈ +12 points vs marché |
| EXP13 (01/12) | Heikin Ashi en système ou en sortie ? | **Rejeté** : 11-37 trades/an, 0 % des réglages meilleurs ; affiché pour information |
| EXP12 (01/12) | Règles plus rapides (EMA10/30) ? | Mieux sur BTC (+27 %/an, perte max -29 %) mais pas sur ETH → non adoptées ; simulation en parallèle proposée |
| EXP11 (30/11) | Positions COT comme prudence ? | **Rejetées** : sur BTC 2024-2026, rendement divisé par 2 pour 4 points de perte max en moins |
| EXP10 (30/11) | Panier BTC+ETH+BNB avec les réglages réels ? | **Non adopté** : bat BTC seul sur 44 % / 50 % des réglages ; l'avantage d'EXP05 disparaît. BTC seul confirmé |
| EXP09 (30/11) | Indicateurs AEGIS pour le jour d'entrée ? | **Rejetés** : Heikin Ashi / MACD neutres, repli Bollinger / RSI nuisibles (ratent les débuts de tendance) |
| EXP08 (30/11) | Taille selon la volatilité ? | **Non adoptée** : « cible 40 % » un peu mieux sur BTC (perte max -30 % au lieu de -34 %), échoue sur ETH 2020-2023 ; candidat si l'enveloppe grossit |
| EXP07 (30/11) | Vendre à découvert pendant les baisses ? | **Rejeté** : 0 % des réglages améliorés (BTC, ETH) ; coût de marge ≈ 22 %/an + rebonds |
| EXP06 (22/11) | Quel stop ? | Stop proche coûteux ; −20 % fixe échoue sur ETH ; **suiveur 12 ATR** gratuit sur BTC et ETH, utile seulement en cas de panne prolongée ; verrou anti-rachat rejeté |

### Résultats de référence

| Période | Gardien | Acheter et garder |
|---|---|---|
| Contrôle 2024 → oct. 2026 (labo, médiane, limit) | ≈ +68 à +70 %, pire baisse ≈ −34 % | ≈ +75 %, pire baisse ≈ −52 % |
| Mode d'essai 2024 → 21/11/2026 (vrai code) | **+89 %**, pire baisse −34 % | +36 %, pire baisse −52 % |
| Avril → juillet 2021 (krach de mai) | −22 % (pire baisse −27 %) | −32 % (pire baisse −52 %) |
| 2022 | ≈ 0 % | −63 % |

**Limites :** peu de trades (≈ 18 en 7 ans) ; le passé ne garantit pas l'avenir ; prévoir une baisse possible d'au moins −50 % de l'enveloppe.
Une étude de novembre 2026 (arXiv 2611.01951) confirme : les stratégies crypto très actives deviennent perdantes une fois les frais comptés.

---

## 7. État technique (branche `feature/orion-protocol-v1`)

### Fichiers

| Fichier | Rôle |
|---|---|
| `app.py` | Serveur Flask : pages, horloge horaire, simulation, réconciliation, gardien réel, notifications, ancien webhook (désactivé) |
| `gardien.py` | Signal journalier en Python pur : bougies Kraken (OHLC), EMA, ATR, rejeu de la règle, journal |
| `gardien_sim.py` | Portefeuille simulé, stop simulé, rejeu historique, mode d'essai |
| `gardien_live.py` | **Vrais ordres Kraken** : achat/vente limit, stop-loss, ordre-test, **gardien réel automatique** (`live_step`) |
| `gardien_reconcile.py` | Réconciliation ORION ↔ Kraken (lecture seule) + explications sans montant |
| `notify.py` | Notifications téléphone ntfy (jamais bloquantes) |
| `pages/essai.html` | Page du mode d'essai |
| `data/btceur_journalier.csv` | Historique journalier BTC/EUR 2020-2026 (mode d'essai) |
| `tradingview/orion_gardien_v1.pine` | Indicateur TradingView « ORION Gardien v1.1 » (affichage, bougies d'1 jour uniquement) |
| `tests/` | **105 tests**, tous réussis, 100 % hors ligne (`pytest -q`) — dont rejeu bot = labo, 13 scénarios du gardien réel contre un faux Kraken, test d'envoi réel vers ccxt intercepté |
| `lab/` | Laboratoire (données, moteur, stratégies, EXP01-06, rapports `lab/results/`) |
| `docs/MEMORY_ORION.md` | Mémoire vivante datée (**fait foi**) |
| `docs/MEMORY_ORION_COMPLET.md` | Ce document |
| `docs/LAB_JOURNAL.md` | Journal des expériences |
| `docs/veille/` | Veilles hebdomadaires (15/11, 22/11, 29/11) |
| `CLAUDE.md` | Consignes permanentes pour l'assistant |
| `requirements.txt` | Flask, gunicorn, **ccxt==4.5.93 (figé le 22/11)** |
| `render.yaml` | Non utilisé par Render (les vrais réglages sont dans le tableau de bord) |
| `tools/orion_test_dry_run.ps1` | Obsolète (ancien test webhook) |

### Avancement

| Étape | État |
|---|---|
| 1. Signal (`/gardien/signal`) | ✅ 20/11 — parité exacte avec le labo |
| 2. Horloge horaire + journal | ✅ 20/11 |
| 3. Portefeuille simulé | ✅ 20/11 |
| 4. Mémoire durable (disque Render) | ✅ 20/11 |
| 5. Stop de protection 12 ATR | ✅ 22/11 (simulé) ; posé chez Kraken en réel |
| 6. Rejeu historique + mode d'essai | ✅ 22/11 |
| Réconciliation Kraken | ✅ 22/11 manuelle ; 24/11 automatique (démarrage + chaque heure) + verrou |
| ccxt figé | ✅ 22/11 (4.5.93) |
| 7. Ordres réels | ✅ 24/11 codés · ✅ 25/11 ordre-test en validation puis **réel réussi** · ✅ **25/11 16:24 UTC gardien RÉEL activé** |
| Notifications ntfy | ✅ 30/11 actives (sujet long et aléatoire) |
| Pine TradingView v1.1 | ✅ 25/11 installé (alertes impossibles : forfait Basic = 0 alerte technique) |

### Vérification du 30/11/2026 (journaux Render lus par Claude, lecture seule)

- Chaque nuit ≈ 00h40 UTC, ORION a enregistré la bougie de la veille : 25/11 55 042 € · 26/11 55 164 € · 27/11 54 721 € · 28/11 54 271 € · 29/11 54 839 €
  (identiques à la veille et aux calculs de Claude) → **il reçoit bien les prix Kraken**.
- Aucune erreur depuis l'activation ; réconciliation OK depuis le 25/11 16:24 UTC (aucun avertissement) ; redémarrages tous expliqués.
- `/health` du 30/11 17:07 UTC : RÉEL, réconciliation OK (16:51), ordres autorisés, stockage durable, notifications actives.

### Les verrous de sécurité du mode réel

1. **Double verrou** : ordres réels seulement si `DRY_RUN=false` **ET** `GARDIEN_REEL=true`.
2. **Réconciliation** < 2 h et non BLOQUANTE pour **ouvrir** une position (`gardien_real_orders_allowed`).
3. **Se protéger** (stop, vente) reste permis tant que Kraken est lisible et que la position concorde.
4. Enregistrement sur le disque **immédiatement après chaque action** chez Kraken (pas de double ordre après un redémarrage).
5. Une décision par jour clôturé ; jamais deux ordres ouverts en même temps ; stop disparu → reposé.
6. Ancien circuit TradingView coupé (`WEBHOOK_TRADING_ENABLED=false`, `TRAILING_ENABLED=false`, `RESTORE_ON_START=false`).
7. Ordre-test réel : plafonné à 20 €, `confirmer=OUI`, 1 fois / 10 min, réglage `GARDIEN_ORDRE_TEST_AUTORISE` (remettre à `false` après usage).

### Réglages Render (noms seulement)

- **Mode :** `DRY_RUN=false` · `GARDIEN_REEL=true` · `GARDIEN_CAPITAL_EUR=20` · `GARDIEN_ORDRE_TEST_AUTORISE` (doit être `false` hors test).
- **Secrets (jamais ailleurs que dans Render) :** `KRAKEN_API_KEY`, `KRAKEN_API_SECRET`, `WEBHOOK_SECRET`, `NTFY_TOPIC` (le nom de sujet ntfy sert de mot de passe).
- **Stockage :** `GARDIEN_DATA_DIR=/var/data`.
- **Valeurs par défaut du code (non réglées) :** `GARDIEN_STOP_ATR_K=12`, `GARDIEN_FEE_PCT=0.004`, `GARDIEN_STOP_FEE_PCT=0.008`, `GARDIEN_STOP_SLIP_PCT=0.005`,
  `GARDIEN_ACHAT_MAKER_HEURES=12`, `GARDIEN_VENTE_MAKER_HEURES=3`, `GARDIEN_CLOCK_SEC=3600`, `GARDIEN_RECONCILE_MAX_AGE_SEC=7200`.
- **Sécurité ancien circuit :** `ENABLE_SHORTING=false`, `ALLOW_PAYLOAD_SYMBOL=false`, `TRAILING_ENABLED=false`, `RESTORE_ON_START=false`, `WEBHOOK_TRADING_ENABLED` absent (= false).
- **Restes inutilisés** (à nettoyer un jour) : `BAL_CACHE_TTL_SEC`, `DDOS_LOCKOUT_COOLDOWN_SEC`, `PRIVATE_MIN_INTERVAL_MS`, `SELL_DUST_COOLDOWN_SEC`, `RISK_PCT`, `BASE_RESERVE`,
  `SELL_SPLIT_CHUNKS`, `FIXED_QUOTE_PER_TRADE`, `FEE_BUFFER_PCT`, `TRAIL_*`, `ORDER_TYPE`, `STATE_FILE`.

### Points ouverts (non bloquants)

- Délais maker 12 h / 3 h à valider lors du premier vrai cycle.
- `MAX_PRICE_DEVIATION_PCT` (ancien circuit) non branché ; nettoyage des réglages inutilisés.
- ccxt 4.5.94 sortie le 23/11 : rien d'utile pour ORION → rester en 4.5.93 (relancer les tests avant tout changement).

---

## 8. Surveillance et rappels

| Niveau | Quoi | Quand |
|---|---|---|
| ORION | signal, réconciliation, ordres, stop | toutes les heures |
| Kraken | stop de protection (même si ORION est arrêté) | en permanence, dès qu'une position existe |
| Render + Apps Script + UptimeRobot | serveur relancé s'il plante ; site vérifié | chaque minute |
| **Notifications ntfy** | 🟢 achat · 🔵 vente · 🛡️ stop posé/remonté/exécuté · 📈📉 changement de signal · 🔴/🟠/✅ réconciliation · ⚠️ erreur · redémarrage | **uniquement quand quelque chose change** |
| **Veille du dimanche** | tâche « Veille ORION hebdomadaire » (`trig_01XpYiBBrRqTeStQxWpSLrLb`), dimanche 19h36 Paris, notification téléphone ; écrit « ⚠ SIGNAL D'ACHAT PROCHE OU ACTIF » si les conditions sont à moins de 5 % | chaque semaine |
| **Rappel unique** | tâche « Rappel ORION : alerte TradingView et point gardien » (`trig_01QmCxQtv1ZUphsgCVjyQowt`) | **15/01/2027 à 10h** (Paris) |

Les veilles ne peuvent pas écrire sur GitHub : à chaque séance, Claude récupère le rapport (dernier message de leur session) et l'enregistre dans `docs/veille/`.

---

## 9. Feuille de route

### Maintenant
- **Laisser tourner.** Rien à faire au quotidien. Le premier achat réel viendra avec la tendance.
- Au premier cycle réel : vérifier ensemble l'achat, le stop chez Kraken, la vente, les frais, et valider les délais maker.

### Ensuite (décisions du propriétaire)
- **Enveloppe définitive** après un cycle réel réussi. Règle : un montant dont on accepte de voir la moitié disparaître temporairement ; jamais d'argent emprunté.
- **Laboratoire :** toutes les pistes en réserve ont été testées le 30/11 (EXP07 à EXP11) ; aucune ne bat le gardien BTC seul à 100 %.
  Candidat gardé : « cible de volatilité 40 % » (EXP08) si l'enveloppe grossit.
- **TradingView** : alertes possibles seulement avec un forfait payant (facultatif).

### Abandonné (preuves du labo)
- Scalping / day-trading (15 min, 1 h) : perdant net de frais (EXP01 + constat réel 25/11).
- Vente à découvert (« gardien baissier ») : rejetée (EXP07, 30/11).
- Indicateurs AEGIS pour le jour d'entrée (EXP09), panier BTC+ETH+BNB (EXP10), positions COT (EXP11) : non retenus (30/11).
- Ancien Pine « Scalp Suiveur v3.1 » : obsolète (et contenait un ancien mot de passe webhook en clair, devenu invalide).

---

## 10. Règles permanentes (non négociables)

1. **Jamais de changement d'argent réel** (montant, mode, ordres) sans décision explicite du propriétaire.
2. **Jamais de secret** dans un fichier, un commit, un message ou une capture d'écran.
   - Expositions passées : 11/11, 20/11 et **25/11** (export `.env` de Render partagé) → clés et mot de passe renouvelés à chaque fois.
   - Pour montrer les réglages Render : **capture de l'écran Environment** (valeurs masquées), **jamais** l'export `.env`.
   - Masquer le nom du sujet ntfy sur les captures.
3. **Une seule modification technique à la fois**, testée (`pytest -q`) avant envoi ; limiter les envois sur `feature/orion-protocol-v1` (chaque envoi redémarre le bot).
4. **Ne jamais inventer un paramètre de trading** : le mesurer au laboratoire.
5. **Toujours raisonner net de frais** (Kraken + glissement).
6. Ne jamais effacer une position si une vente réelle a échoué.
7. Ne pas toucher aux 20 € sur Kraken, à la clé API ni aux réglages Render sans en parler.
8. Fin de séance : mettre à jour `docs/MEMORY_ORION.md` (date, état, prochaine action, ligne datée) ; toute expérience → `docs/LAB_JOURNAL.md`.

---

## 11. Journal des séances (novembre 2026)

| Date | Ce qui a été fait |
|---|---|
| 07/11 | Reprise : diagnostic et correctif de la taille d'ordre en simulation, premiers tests |
| 09/11 | Accès GitHub de Claude, correctif envoyé |
| 10/11 | `render.yaml` sécurisé ; laboratoire ; EXP01 ; veille hebdomadaire programmée |
| 11/11 | Rôles des outils expliqués ; plan Starter ; secrets exposés puis renouvelés ; test réel du correctif ; EXP02, EXP03 ; **voie A** |
| 15/11 | 1re veille : BTC −12 %, frais 0,40 / 0,80 % |
| 18/11 | Veille récupérée ; procédure « nouvelle conversation » |
| 20/11 | **Option 1** ; gardien étapes 1-3 ; EXP04a, EXP04b, EXP05 ; frais officiels ; webhooks TradingView coupés ; mémoire complète ; **disque persistant** (étape 4) |
| 22/11 | EXP06 ; **stop suiveur 12 ATR** ; étape 5 ; rejeu historique ; ccxt figé ; réconciliation manuelle ; mode d'essai + page ; veille 22/11 |
| 24/11 | Réconciliation automatique + verrou ; « Requête » cochée ; ordre-test préparé ; **ordres automatiques branchés** (double verrou) |
| 25/11 | Nouveau mot de passe ; ordre-test en validation OK ; export `.env` exposé → clés renouvelées ; **ordre-test réel réussi** ; **enveloppe 20 € et GO → gardien RÉEL** ; mesure des délais d'attente ; Pine v1.1 installé ; rappels ; code des notifications ntfy |
| 29/11 | Veille : pas de signal, BTC ≈ 54 300 €, ccxt 4.5.94 (ignorée), Sénat rejette les amendements crypto |
| 30/11 | Veille 29/11 enregistrée ; **notifications ntfy actives** ; vérification complète des journaux Render : tout fonctionne ; cette mémoire complète réécrite |
