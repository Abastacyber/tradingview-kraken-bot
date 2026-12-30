# ORION — JOURNAL DU LABORATOIRE

Chaque expérience est datée, avec la question posée, la réponse des données,
et ce qu'on en retient. On n'efface jamais une entrée : si une conclusion est
remise en cause plus tard, on ajoute une nouvelle entrée qui la corrige.

---

## EXP01 — 10/11/2026 — Frais, horizon de temps et sorties

Rapport complet : `lab/results/EXP01_frais_horizon.md` · Script : `lab/exp01_frais_et_horizon.py`

**Données :** BTC/EUR, janvier 2020 → octobre 2026, bougies de 15 minutes (≈ 239 000).
Étude 2020-2023, contrôle 2024-2026. Aucune optimisation : réglages standards, tous publiés.

### Ce que disent les données

1. **En 15 minutes, tout perd — même sans être mauvais.**
   Le gain brut moyen par trade des stratégies testées est de l'ordre de 0,01 % à 0,1 %.
   Un aller-retour coûte ≈ 0,9 % (taker 0,40 % × 2 + glissement). Le coût est 10 à 80 fois
   plus grand que l'avantage. Résultat : capital détruit (-95 % à -100 %) sur chaque période.

2. **Les sorties ORION actuelles (stop 3 %, trailing +0,4 % / 0,2 %) sont perdantes par construction.**
   Sans frais : à peu près à l'équilibre (57 % de trades gagnants). Avec les frais réels :
   -0,9 % par trade, environ 30 trades par mois → ruine. Confirme l'alerte de la Bible (Partie 09).

3. **Passer en ordres limit (maker) aide, mais ne sauve pas le 15 minutes.**
   Perte par trade divisée par ~2, toujours largement négative.

4. **Les stratégies de tendance deviennent rentables à partir du 4 heures, et nettement en journalier.**
   Exemples, période de contrôle 2024-2026, ordres market 0,40 % :
   - EMA 20/50 + filtre EMA200, **4 h** : +37 %, perte maximale -20 %, profit factor 1,83, 28 trades.
   - Donchian 55/20, **4 h** : +29 %, perte maximale -30 %, 40 trades.
   - EMA 20/50 + filtre EMA200, **1 jour** : +46 %, perte maximale -21 %, 7 trades.
   - Acheter et conserver (référence) : +77 %, perte maximale -52 %.

5. **Le retour à la moyenne (RSI2, héritage Connors d'AEGIS) ne survit pas aux frais** sur aucun horizon testé.

6. **Si les frais Kraken ont réellement doublé (taker 0,80 %, non confirmé)**, seule la tendance
   journalière et l'EMA 4 h restent positives ; le reste devient nul ou perdant.

### Ce qu'on en retient (leçons)

- La question n°1 n'est pas « quel indicateur ? » mais « **quel horizon permet de battre les frais ?** ».
- La tendance en 4 h / 1 jour gagne **moins** que l'achat-conservation en marché haussier, mais avec
  une perte maximale 2 à 2,5 fois plus faible et en n'étant investi que 15 à 25 % du temps.
- **Prudence statistique :** 7 à 40 trades sur la période de contrôle, c'est peu. Ce sont des pistes,
  pas des preuves. Prochaine étape : tests de robustesse (réglages voisins, année par année, tirages aléatoires).

### Questions ouvertes

- Frais réels du compte Kraken aujourd'hui (voir le compte, ou un relevé de trade récent).
- Peut-on garder un signal 4 h / 1 jour et utiliser le 15 min uniquement pour mieux placer l'entrée ?
- Taille de position selon la volatilité (risquer un montant fixe, pas investir un montant fixe).

---

## EXP02 — 11/11/2026 — Robustesse du suivi de tendance (4 h et journalier)

Rapport complet : `lab/results/EXP02_robustesse.md` · Script : `lab/exp02_robustesse.py`

**Question :** les bons résultats d'EXP01 en 4 h / 1 jour sont-ils solides ou dus à la chance ?
Trois tests : réglages voisins (49 réglages par horizon, chacun avec 2 niveaux de frais), année par année, 10 000 tirages aléatoires.

### Ce que disent les données

1. **Un seul candidat solide : le croisement de moyennes EMA en JOURNALIER.**
   Sur 32 réglages voisins, 100 % sont positifs en étude ET en contrôle (frais 0,40 %),
   97 % encore avec des frais doublés à 0,80 %. Résultat médian en contrôle 2024-2026 : +33 %
   (+25 % à 0,80 %), profit factor médian 2,4. C'est un « plateau », pas un pic de chance.
2. **Le 4 h est fragile.** EMA : 56 % des réglages positifs sur les deux périodes, Donchian 41 %.
   Avec des frais à 0,80 %, quasiment tout devient perdant. → Le 4 h dépend trop des frais.
3. **La cassure Donchian en journalier est moyenne** : 59 % de réglages positifs en contrôle.
4. **Année par année (EMA 20/50 + EMA200, journalier, frais 0,40 %) vs acheter et garder :**
   2020 +211 % (B&H +261 %) · 2021 +41 % (+69 %) · **2022 0 % (B&H -63 %)** · 2023 +25 % (+148 %) ·
   2024 +33 % (+125 %) · **2025 -4 % (B&H -18 %)** · **2026 +12 % (B&H -9 %)**.
   → Elle gagne moins dans les fortes hausses, mais **évite l'essentiel des chutes**. C'est son rôle.
5. **Tirages aléatoires sur 2 ans** (journalier EMA) : 14 % de risque de perdre, résultat médian +54 %,
   perte maximale médiane -8 %, mauvais cas -18 %. 4 h : 25-31 % de risque de perdre, pertes max -21 à -47 %.

### Leçons

- Le cœur le plus prometteur pour ORION est un **suivi de tendance en journalier** : peu de trades
  (≈ 3 par an), donc les frais pèsent peu, même s'ils ont doublé.
- **Limite importante :** ≈ 18 trades sur 7 ans. La robustesse vient du plateau de réglages, pas du nombre
  de trades. Il faudra confirmer sur d'autres marchés (ETH, autres périodes) avant d'y engager de l'argent.
- Un bot à 3 trades par an ne « fait » pas grand-chose : son intérêt est de **protéger le capital dans les
  marchés baissiers** tout en captant une bonne partie des hausses.

### Prochaines questions (EXP03)

- Taille de position selon le risque (risquer 1 % du capital par trade au lieu d'investir 100 %).
- Combiner : tendance journalière comme « feu vert », et le 4 h / 15 min uniquement pour mieux entrer.
- Même test sur ETH/EUR pour vérifier que ce n'est pas propre au BTC.

---

## EXP03 — 11/11/2026 — Préparer le gardien de tendance journalier (voie A choisie)

Rapport complet : `lab/results/EXP03_gardien_journalier.md` · Script : `lab/exp03_gardien_journalier.py`

**Décision du propriétaire (11/11) :** voie A — ORION devient un gardien de tendance journalier.

### Ce que disent les données

1. **Entrée « état » > entrée « croisement ».** « État » = être acheteur tant que EMA rapide > EMA lente
   ET prix > EMA200 (et pas seulement le jour du croisement).
   - BTC/EUR, sortie sur signal seul : 100 % des 16 réglages gagnants sur les 2 périodes, même à 0,80 % de frais.
     Contrôle 2024-2026 médian **+68 %** (acheter et garder +77 %), perte max médiane **-34 %** (B&H -52 %).
   - **ETH/EUR (confirmation sur un autre marché) :** « état » 100 % de réglages gagnants, médian **+40 %**
     alors qu'acheter et garder fait **-5 %** sur la même période. L'entrée « croisement » échoue sur ETH
     (3 trades seulement, ratés). → **la règle « état » se généralise, la règle « croisement » non.**
2. **Sorties :** avec l'entrée « état », le trailing 4 ATR est **nuisible** (allers-retours, frais). La sortie
   sur signal (EMA rapide repasse sous la lente) est la meilleure. Un stop de protection à 3 ATR coûte un peu
   (BTC +62 % au lieu de +68 %) mais protège contre un krach brutal ou une panne du serveur.
3. **Signal au 10/11/2026 :** BTC 66 005 € sous EMA20 (69 449), EMA50 (70 249) et EMA200 (66 909)
   → conditions d'achat **non réunies** : le gardien serait en euros. ETH : idem.

### Règle candidate « ORION GARDIEN v1 » (à implémenter, puis valider en DRY_RUN)

- Données : bougies journalières Kraken BTC/EUR, décision une fois par jour après la clôture (00:00 UTC).
- Achat si EMA20 > EMA50 et clôture > EMA200 (réglage central d'un plateau de 16 réglages tous gagnants).
- Vente si EMA20 < EMA50.
- Stop de protection posé directement chez Kraken (≈ 3 ATR) : une assurance, pas un outil de sortie.
- Capital : uniquement l'enveloppe ORION définie (jamais tout le solde Kraken).

### Limites

- Peu de trades (6 à 10 sur la période de contrôle). Robustesse = plateau de réglages + 2 marchés.
- Le passé ne garantit pas l'avenir : prévoir une perte maximale possible **d'au moins -50 %** de l'enveloppe.

---

## EXP04a — 20/11/2026 — Le taux de financement (levier des traders) aide-t-il le gardien ?

Rapport : `lab/results/EXP04a_funding.md` · Script : `lab/exp04a_funding.py` · Données : `lab/data_funding.py`

**Hypothèses fixées avant de regarder les résultats** (seuils = quantiles 80 % / 90 % de 2020-2023 uniquement) :
H1 ne pas acheter quand le levier est extrême · H2 investir 50 % quand il est élevé · H3 vendre quand il est extrême.

### Ce que disent les données

- **BTC : aucune variante ne bat le gardien seul** sur la période de contrôle (0 à 31 % des réglages), à 0,80 % comme à 0,40 % de frais.
  Le dosage à 50 % réduit un peu la perte maximale (-32 % au lieu de -35 %) mais coûte beaucoup de rendement (+41 % au lieu de +58 %).
- **ETH : H1 (veto q80) bat le gardien en contrôle (100 % des réglages) mais fait pire en étude (0 %)** → résultat incohérent = hasard. Rejeté.
- H3 (vendre sur levier extrême) est la pire : en tendance haussière, l'euphorie dure souvent plus longtemps qu'on ne le croit.

### Leçons

- **Rejeté : le taux de financement n'apporte rien au gardien journalier.** La tendance contient déjà l'information.
- Un indicateur « suivi par les pros » n'est pas automatiquement utile : c'est exactement pourquoi tout passe par le laboratoire.
- Méthode validée : hypothèses écrites avant, seuils calculés sur la seule période d'étude, critère de cohérence étude + contrôle + 2 marchés.

### Suite (EXP04b)

Indice Peur & Avidité, positions COT (CFTC), volatilité implicite (Deribit), flux ETF — nécessite d'autoriser de nouvelles sources
de données dans l'environnement (accord du propriétaire). Puis indicateurs AEGIS (Bollinger, Heikin Ashi) comme aide à l'entrée.

---

## EXP04b — 20/11/2026 — Autres marchés + données institutionnelles et de sentiment

Rapport : `lab/results/EXP04b_marches_institutionnels.md` · Script : `lab/exp04b_marches_et_institutionnels.py` · Données : `lab/data_alt.py`

### A. Le gardien sur d'autres marchés (16 réglages voisins, frais 0,80 %)

| Marché | Réglages gagnants étude ET contrôle | Gardien contrôle | Acheter-garder contrôle | Verdict |
|---|---|---|---|---|
| BTC/EUR | 100 % | +58 % (perte max -35 %) | +75 % (-52 %) | ✅ robuste |
| ETH/EUR | 94 % | +32 % (-46 %) | -6 % (-67 %) | ✅ robuste |
| BNB/EUR | 100 % | +97 % (-47 %) | +116 % (-58 %) | ✅ robuste (disponibilité sur Kraken à vérifier) |
| XRP, DOGE | 12 % / 0 % | positif en contrôle mais perdant en étude | | ❌ pas fiable |
| SOL, ADA | 25 % | perdant | | ❌ |
| EUR/USD (devise) | 0 % | -14 % | +1 % | ❌ trop calme : les mouvements ne couvrent pas les frais |
| Or (PAXG) | 0 % | +68 % en contrôle, mais perdant en 2021-2023 (marché sans tendance) | +89 % | ❌ non robuste |

→ **La règle fonctionne sur les grandes cryptos liquides à longues tendances (BTC, ETH, BNB), pas partout.**
Pas une formule universelle : chaque marché doit passer le test avant d'être tradé.

### B. Filtres « institutionnels » et de sentiment (BTC et ETH, frais 0,80 %)

- **Peur & Avidité** : aucun effet sur BTC (les achats du gardien arrivent rarement en avidité extrême) ;
  sur ETH, le veto est nuisible et le dosage incohérent (mieux en contrôle, pas en étude). ❌ Rejeté.
- **Volatilité implicite (DVOL)** : aucun effet. ❌ Rejeté.
- **Positions COT des gestionnaires d'actifs** : réduire la mise quand les fonds réduisent leur position **diminue la perte
  maximale dans 100 % des réglages, sur BTC et ETH** (BTC -32 % au lieu de -35 % ; ETH -34 % au lieu de -46 %).
  Mais sur BTC le rendement baisse nettement (+38 % au lieu de +58 %). Rendement/risque meilleur sur ETH, moins bon sur BTC.
  ⚠️ Incohérent entre marchés → **non adopté**, gardé comme **candidat à revoir** (outil de réduction du risque, pas de performance).

### Leçons

- Le cœur simple (tendance journalière) reste le meilleur. **Ajouter des indicateurs « de pros » n'a rien amélioré de façon fiable.**
- La vraie piste d'amélioration suivante est probablement la **diversification** : gardien sur BTC + ETH (+ BNB si disponible sur Kraken),
  qui ne chutent pas toujours en même temps → à tester (EXP05).
- Reste à tester : indicateurs AEGIS (Bollinger, Heikin Ashi) pour mieux placer l'entrée.

---

## EXP05 — 20/11/2026 — Diversifier le gardien (BTC seul / BTC+ETH / BTC+ETH+BNB)

Rapport : `lab/results/EXP05_diversification.md` · Script : `lab/exp05_diversification.py`

Enveloppes à parts égales, un gardien par marché, 16 réglages voisins. Critère fixé avant : meilleur rapport
rendement ÷ perte max que BTC seul, sur l'étude ET le contrôle, pour la majorité des réglages.

### Ce que disent les données (période de contrôle 2024-2026)

| Portefeuille | Ordres limit 0,40 % | Ordres market 0,80 % | Réglages meilleurs que BTC seul |
|---|---|---|---|
| BTC seul | +70 %, perte max -34 % | +58 %, -35 % | — |
| BTC + ETH | +61 %, -35 % | +48 %, -35 % | 25-31 % ❌ |
| BTC + ETH + BNB (rééquilibrage annuel) | **+78 %, -30 %** | **+67 %, -32 %** | 62 % ✅ (100 % en étude) |

- **BTC + ETH n'aide pas** : les deux bougent trop ensemble (corrélation 0,81).
- **Ajouter BNB aide** (corrélation plus faible, 0,66) : un peu plus de rendement et une perte max plus faible. Le critère
  est rempli, mais de peu en contrôle (62 %). La période d'étude (100 %) est flattée par l'envolée des altcoins de 2021.
- **Ordres limit vs market : +12 points sur BTC en contrôle** (+70 % au lieu de +58 %). Confirme le choix des ordres limit.

### Leçons et décision proposée

- Gardien v1 = **BTC seul** (le plus simple et le plus solide). Panier BTC + ETH + BNB = **variante v2 candidate**,
  une fois le gardien BTC validé en réel.
- Prudence sur BNB : c'est le jeton de la plateforme Binance → risque propre à une seule entreprise.

---

## EXP06 — 20/11/2026 — Calibrer le stop de protection du gardien (avant l'étape 5)

Rapport : `lab/results/EXP06_stop_protection.md` · Script : `lab/exp06_stop_protection.py`
Moteur : ajout des frais/glissement propres aux sorties par stop (`Costs.fee_stop`, `Costs.slip_stop`) et du verrou
« pas de rachat après un stop tant que le signal ne s'est pas remis à zéro » (`Exits.no_reentry_after_stop`), avec 2 tests.

Hypothèses écrites avant : achats/ventes sur signal en ordres limit 0,40 % + 0,05 % ; sortie par stop = taker 0,80 %
+ 0,50 % de glissement. Scénario PANNE : la vente sur signal arrive 7 jours en retard (serveur arrêté), seul le stop chez Kraken agit.
Critère fixé avant : (a) ≥ 90 % de réglages gagnants sur 2 périodes, (b) ≤ 3 points de rendement médian perdus en étude
ET en contrôle, (c) ≤ 1 déclenchement/an ; parmi les acceptables, la meilleure « pire perte d'un trade » en PANNE ; ETH ne doit pas contredire.

### Ce que disent les données (BTC/EUR, contrôle 2024-2026, médianes sur 16 réglages)

| Stop | Contrôle | Déclenchements/an | Pire trade en PANNE | ETH contrôle (sans stop : +40 %) |
|---|---|---|---|---|
| aucun | +68 % | 0 | -33 % | +40 % |
| initial 3 ATR | +57 % | 0,9 | -16 % | +32 % |
| initial -15 % | +66 % | 0,2 | -17 % | +26 % ❌ |
| initial -20 % | +68 % | 0 | -21 % | +28 % ❌ |
| initial 8 ATR | +68 % | 0 | -38 % | +40 % |
| suiveur 12 ATR | +68 % | 0 | -26 % | +40 % ✅ |
| suiveur -20 % / -25 % du plus haut | +61 % / +67 % (étude divisée par 2) | 1,9 / 0,9 | -20 % / -25 % | +6 % / +4 % ❌ |

1. **Confirmé : un stop qui se déclenche en temps normal COÛTE** (3 ATR, -15 %, suiveurs en %). Le gardien sort déjà
   sur signal ; un stop proche ne fait qu'ajouter des allers-retours taxés.
2. **Le verrou anti-rachat n'aide pas de façon fiable** (aide BTC avec 3 ATR, nuit fortement sur ETH). ❌ Non adopté.
3. **Le critère désigne « initial -20 % » sur BTC, mais ETH le contredit** (contrôle +28 % au lieu de +40 %) : un seuil fixe
   en % ne s'adapte pas à un marché plus agité. → choix rejeté par la règle de confirmation.
4. **Le stop suiveur 12 ATR passe le critère sur BTC ET ETH** : il ne s'est déclenché quasiment jamais en 7 ans
   (coût nul), et dans le scénario PANNE il ramène la pire perte d'un trade BTC de -33 % à -26 %.
5. **Limite importante :** le gain en PANNE n'est pas stable selon le réglage (10 ATR : -17 % ; 12 : -26 % ; 14 : -34 % ;
   16 : -43 %). Il dépend de 1 ou 2 krachs historiques : **les données ne permettent pas de calibrer finement une
   assurance anti-panne**. Ce qui est solide : un stop très large ne coûte rien ; un stop proche coûte.
   12 ATR ≈ 35 à 50 % sous le plus haut selon la volatilité (ATR BTC ≈ 4 % du prix par jour).

### Décision proposée (au propriétaire)

- Stop de protection du gardien v1 = **suiveur 12 ATR** (plus haut depuis l'achat − 12 × ATR14 journalier),
  remonté une fois par jour après la clôture, jamais redescendu, posé chez Kraken. **Une assurance contre la panne
  prolongée ou le krach extrême, pas un outil de sortie.** Pas de verrou anti-rachat.
- Alternative plus simple : stop initial fixe (posé une fois à l'achat, jamais modifié) — mais aucun seuil fixe testé
  n'est à la fois gratuit et utile sur les deux marchés.

---

## EXP07 — 30/11/2026 — « Gardien baissier » : vendre à découvert pendant les baisses ?

Rapport : `lab/results/EXP07_gardien_baissier.md` · Script : `lab/exp07_gardien_baissier.py`

**Règle testée (miroir exact du gardien) :** vente à découvert (marge Kraken Pro, levier 1) quand EMA rapide < lente ET prix < EMA200 ;
rachat quand rapide > lente ; stop suiveur 12 ATR des deux côtés. **Coûts officiels de marge Kraken** (page support mise à jour le 28/07/2026) :
BTC 0,01 % à l'ouverture + 0,01 % toutes les 4 h (≈ 22 %/an) ; ETH 0,02 % + 0,02 %/4 h (≈ 44 %/an) ; en plus des frais de transaction.
**Hypothèse fixée avant :** meilleur rapport rendement ÷ perte max que le gardien seul, étude ET contrôle, majorité des 16 réglages, BTC ET ETH.

### Ce que disent les données

| Contrôle 2024-2026 (médiane, ordres limit) | Gardien seul | Gardien + baissier |
|---|---|---|
| BTC | **+71 %**, perte max -34 % | +9 %, perte max -56 % |
| ETH | **+43 %**, perte max -44 % | +34 %, perte max -55 % |

- **0 % des réglages améliorés**, sur BTC et ETH, étude et contrôle, ordres limit ou immédiats. Rejet net.
- Même en 2022 (BTC -63 %), le côté baissier ne rapporte que +17 % sur BTC, et il coûte très cher en 2021 et 2023
  (rebonds violents des marchés baissiers qui déclenchent les stops, + coût de détention de la marge).

### Leçons

- **Rejeté : pas de vente à découvert.** Le BTC monte sur le long terme ; parier contre lui coûte en marge et en rebonds.
- Le rôle du gardien pendant les baisses est **d'être en euros**, pas de chercher à gagner : c'est exactement ce qu'il fait.
- Autres raisons de prudence : risque de liquidation (tout le solde Kraken peut servir de garantie), éligibilité de la marge
  pour un particulier en France non vérifiée.

---

## EXP08 — 30/11/2026 — Taille de position selon la volatilité

Rapport : `lab/results/EXP08_taille_volatilite.md` · Script : `lab/exp08_taille_volatilite.py`

**Question :** investir moins de 100 % de l'enveloppe quand le marché est agité améliore-t-il le gardien (long, stop 12 ATR, ordres limit) ?
**Variantes fixées avant :** cible de volatilité 40 % / an, cible 60 % / an (part = cible ÷ volatilité des 30 derniers jours, plafonnée à 100 %,
fixée le jour de l'achat), risque fixe 15 % (part = 15 % ÷ distance du stop 12 ATR). Chaque variante est comparée au 100 % ET à un
« témoin » qui investit toujours sa part moyenne (miser moins réduit mécaniquement pertes et gains).
**Critère :** meilleur Calmar (rendement annuel ÷ |perte max|) que le 100 % et que le témoin, étude ET contrôle, majorité des 16 réglages, BTC ET ETH.

### Ce que disent les données

| | BTC étude | BTC contrôle | ETH étude | ETH contrôle | Verdict |
|---|---|---|---|---|---|
| Cible 40 % (part moyenne 85 % BTC, 73 % ETH) | ✅ 94 % des réglages | ✅ 62 % | ❌ 0 % (vs 100 %) | ✅ 88 % | **échoue de peu** |
| Cible 60 % (≈ 98 % investi) | ✅ | ❌ 12 % | ❌ 0 % | ✅ | ❌ (presque identique au 100 %) |
| Risque fixe 15 % (≈ 35-40 % investi) | ❌ 12 % | ❌ 50 % | ❌ 0 % | ❌ 50 % | ❌ divise le rendement par 2 |

- **Cible 40 % sur BTC** (le marché du gardien réel) : mieux sur les deux périodes, mais **gain modeste** — contrôle 2024-2026 :
  +18,9 %/an et perte max -30 % au lieu de +20,9 %/an et -34 % ; Calmar 0,66 au lieu de 0,64.
- Sur ETH, elle échoue en 2020-2023 : en pleine envolée très agitée, miser moins a fait rater une partie de la hausse.

### Leçons

- **Non adopté** (critère non rempli sur ETH ; gain sur BTC trop faible pour justifier une modification du bot réel).
- Gardé comme **candidat** « cible de volatilité 40 % » : à revoir si l'enveloppe grossit (réduire la perte max de ≈ 4 points
  devient plus intéressant avec un capital plus important) ou avec plus d'historique.
- Le gardien à 100 % reste le meilleur compromis simplicité / résultat.

---

## EXP09 — 30/11/2026 — Indicateurs AEGIS pour choisir le jour d'entrée

Rapport : `lab/results/EXP09_indicateurs_aegis.md` · Script : `lab/exp09_indicateurs_aegis.py`

**Question :** quand le gardien est au vert, attendre la confirmation d'un indicateur AEGIS avant d'acheter améliore-t-il le résultat ?
**Variantes fixées avant (journalier) :** Heikin Ashi vert ; Heikin Ashi vert sans mèche basse ; Bollinger repli vers la moyenne 20 j ;
Bollinger pas au-dessus de la bande haute ; histogramme MACD > 0 ; Connors RSI 2 j < 30. Sorties inchangées.
**Critère :** meilleur Calmar que le gardien seul, étude ET contrôle, majorité des 16 réglages, BTC ET ETH.

### Ce que disent les données (% des réglages meilleurs que le gardien seul)

| Indicateur | BTC étude | BTC contrôle | ETH étude | ETH contrôle | Verdict |
|---|---|---|---|---|---|
| Heikin Ashi vert | 19 % | 25 % | 6 % | 25 % | ❌ quasi neutre |
| Heikin Ashi vert fort | 25 % | 6 % | 0 % | 81 % | ❌ incohérent |
| Bollinger repli vers la moyenne | 0 % | 44 % | 0 % | 0 % | ❌ nuisible (BTC étude : 30 %/an au lieu de 53 %) |
| Bollinger pas au-dessus de la bande haute | 6 % | 6 % | 75 % | 6 % | ❌ |
| MACD > 0 | 6 % | 19 % | 0 % | 31 % | ❌ neutre (le MACD dit la même chose que les EMA) |
| Connors RSI repli | 0 % | 56 % | 0 % | 6 % | ❌ nuisible en étude |

### Leçons

- **Rejeté : aucun indicateur AEGIS n'améliore l'entrée du gardien.**
- Attendre un « meilleur jour » (repli Bollinger, RSI) fait **rater les débuts de tendance forte**, qui font l'essentiel du gain
  (BTC 2020-2023 : +30 %/an au lieu de +53 %). Les confirmations (Heikin Ashi, MACD) arrivent presque toujours le même jour
  que le signal du gardien : elles n'apportent rien.
- Le gardien entre déjà au bon moment pour une stratégie de tendance : **acheter dès que la tendance est confirmée**.

---

## EXP10 — 30/11/2026 — Panier BTC + ETH + BNB avec les réglages exacts du gardien réel

Rapport : `lab/results/EXP10_panier_reglages_reels.md` · Script : `lab/exp10_panier_reglages_reels.py`

**Pourquoi refaire EXP05 :** EXP05 (20/11) avait été fait avant le stop 12 ATR et avec rééquilibrage annuel. Ici : réglages réels
(entrée « état », sortie EMA, stop 12 ATR, ordres limit 0,40 %), trois sous-enveloppes égales **sans rééquilibrage** (trois gardiens
indépendants, comme le ferait le bot), + 0,3 % de glissement sur BNB.
**Vérifications Kraken (API publique, 30/11) :** les trois paires sont ouvertes ; minimums ≈ 3,2 € (BTC), 3,0 € (ETH), 3,5 € (BNB) →
compatibles avec 6,67 € par crypto. ⚠️ BNB/EUR : ≈ 0,2 M€ échangés par jour sur Kraken (BTC/EUR ≈ 34 M€).
**Critère fixé avant :** le panier BTC+ETH+BNB bat BTC seul en Calmar, étude ET contrôle, majorité des 16 réglages.

### Ce que disent les données

| | Étude 2020-2023 | Contrôle 2024-2026 | % réglages > BTC seul (étude / contrôle) |
|---|---|---|---|
| BTC seul | +53 %/an, perte max -39 % | +21 %/an, -34 % | — |
| BTC + ETH + BNB | +69 %/an, -51 % | +22 %/an, -33 % | 44 % / 50 % ❌ |
| BTC + ETH | +71 %/an, -42 % | +18 %/an, -35 % | 100 % / 25 % ❌ |
| BTC + BNB | +60 %/an, -59 % | +25 %/an, -36 % | 12 % / 69 % ❌ |

Année par année (contrôle, réglage 20/50) : le panier lisse 2025 (+20 % au lieu de -2 %) mais fait pire en 2026 (-6 % au lieu de +9 %).

### Leçons

- **Non adopté.** Avec les vrais réglages, le petit avantage d'EXP05 disparaît : le panier n'est ni plus rentable ni moins risqué de façon fiable.
  BTC, ETH et BNB chutent ensemble lors des grandes baisses (corrélation 0,66 à 0,81), et le stop + la sortie EMA protègent déjà chaque position.
- Le gardien **BTC seul** reste le meilleur choix : le plus liquide, le plus simple, résultats équivalents.

---

## EXP11 — 30/11/2026 — Positions COT des gestionnaires d'actifs comme outil de prudence (réglages réels)

Rapport : `lab/results/EXP11_cot_prudence.md` · Script : `lab/exp11_cot_prudence.py`

**Pourquoi :** seul candidat « institutionnel » en réserve depuis EXP04b (il réduisait la perte max mais coûtait du rendement).
**Test :** réglages du gardien réel ; « réduction » = position nette des gestionnaires d'actifs (CFTC, CME) plus basse qu'il y a
N = 4, 8 ou 13 semaines (rapport utilisé 4 jours après sa date, jamais avant publication). VETO (pas d'achat tant qu'ils réduisent)
et DOSAGE (achat à 50 % s'ils réduisent), le dosage étant aussi comparé à un témoin à part fixe.
**Critère fixé avant :** meilleur Calmar que le gardien seul (et que le témoin), étude ET contrôle, majorité des 16 réglages,
BTC ET ETH, pour au moins 2 des 3 durées.

### Ce que disent les données

- **BTC, contrôle 2024-2026 : 0 % des réglages améliorés** par le dosage, quelle que soit la durée (rendement ≈ +10 à +12 %/an au lieu
  de +21 %, perte max ≈ -29 % au lieu de -34 %). Le veto fait pire (jusqu'à -4 %/an et -47 % de perte max sur 13 semaines).
- ETH, contrôle : le dosage 4 semaines aide (94 %), mais pas en étude (6 %) ni avec 8/13 semaines → incohérent.

### Leçons

- **Rejeté définitivement** : les positions COT n'améliorent pas le gardien. Les fonds réduisent souvent leurs positions
  pendant les hausses (prises de bénéfices, arbitrages de base) : les suivre fait rater des gains.
- Toutes les pistes en réserve ont été testées (EXP07 à EXP11) : **le gardien BTC seul, investi à 100 %, reste la meilleure
  configuration trouvée**. Seul candidat encore gardé : « cible de volatilité 40 % » (EXP08), si l'enveloppe grossit.

---

## ANALYSE — 30/11/2026 — Pourquoi aucun achat ? Le gardien est-il trop strict ?

Question du propriétaire : pas d'ordre depuis le passage en réel (25/11) ; les règles sont-elles trop strictes ?
Faut-il du levier ou des dérivés pour « trader quand même » ?

**Marché (Kraken, clôture du 29/11) :** 54 839 €, **-29 % depuis le plus haut des 60 derniers jours** (76 888 €), sous l'EMA200 (65 245 €).
**Toutes** les règles de tendance testées sont « en dessous » aujourd'hui, même les plus rapides : EMA20 < EMA50, EMA10 < EMA30, EMA5 < EMA20.
→ Aucune règle de suivi de tendance n'achèterait maintenant, même assouplie.

**Règles plus souples (BTC, stop 12 ATR, limit 0,40 %, 2020 → oct. 2026, un seul réglage chacune — chiffres indicatifs) :**

| Règle | Achats / an | Trades gagnants | Gain moyen / trade | 2024 → oct. 2026 |
|---|---|---|---|---|
| Gardien actuel (EMA20/50 + EMA200) | 2,5 | 44 % | +29 % | +92 % (pire baisse -34 %) |
| Sans filtre EMA200 | 3,2 | 35 % | +22 % | +69 % (-34 %) |
| EMA10/30 + EMA200 | 3,8 | 50 % | +21 % | +108 % (-29 %) |
| EMA10/30 sans filtre | 5,3 | 39 % | +15 % | +94 % (-29 %) |
| EMA5/20 sans filtre | 11 | 29 % | +4 % | +44 % (-43 %) |

- Plus on assouplit, plus on fait de trades, mais **plus la qualité baisse** (EMA5/20 : 11 achats/an, 29 % de gagnants, pire baisse -43 %).
- Le gardien gagne seulement 44 % de ses trades, mais ses gains sont très gros (+29 % en moyenne) : c'est le principe du suivi de tendance.
- EMA10/30 fait mieux sur cette période, mais c'est un réglage isolé vu après coup : ne pas changer sans un test de voisinage complet.

**Anciens trades (scalping 2025) :** l'exemple documenté du 22/08/2025 était perdant (achat ≈ 97 700 €, vente ≈ 97 367 €).
Avec les sorties de l'époque, EXP01 trouve ≈ 57 % de trades gagnants avant frais, mais -0,9 % par trade après frais :
avoir des trades gagnants ne veut pas dire être rentable.

**Levier / dérivés :** le levier ne crée aucun signal (il agrandit seulement les gains ET les pertes), ajoute un coût de marge
(≈ 22 %/an sur BTC chez Kraken) et un risque de liquidation. EXP07 : la vente à découvert dégrade le résultat. → déconseillé.

**Exécution réelle :** déjà validée le 25/11 (ordre-test réel : achat, stop posé et retiré, vente, frais 0,80 % × 2, coût 0,24 €).

---

## EXP12 — 01/12/2026 — Règles plus rapides (famille EMA10/30) contre la famille du gardien

Rapport : `lab/results/EXP12_regles_rapides.md` · Script : `lab/exp12_regles_rapides.py`

**Pourquoi :** l'analyse du 30/11 montrait EMA10/30 + EMA200 meilleur sur 2024-2026, mais c'était un réglage isolé vu après coup.
**Test :** familles de 16 réglages, réglages réels (entrée « état », sortie EMA, stop 12 ATR, limit 0,40 %).
GARDIEN = 10-30 × 40-100 + EMA200 ; RAPIDE = 7-15 × 25-40 + EMA200 ; RAPIDE sans filtre EMA200.
**Critère fixé avant :** ≥ 75 % de réglages gagnants (étude ET contrôle, BTC ET ETH) ET Calmar médian ≥ celui du GARDIEN partout.

### Ce que disent les données (médianes)

| | BTC étude | BTC contrôle | ETH étude | ETH contrôle |
|---|---|---|---|---|
| GARDIEN : rendement/an · perte max · Calmar | +53 % · -39 % · 1,36 | +21 % · -34 % · 0,64 | +85 % · -50 % · 1,70 | +13 % · -44 % · 0,33 |
| RAPIDE + EMA200 | +53 % · -37 % · **1,43** | **+27 % · -29 % · 0,95** | +72 % · -46 % · 1,62 | +5 % · -41 % · 0,13 |
| RAPIDE sans filtre | +42 % · -57 % · 0,75 | +24 % · -32 % · 0,72 | +62 % · -59 % · 1,05 | +17 % · -48 % · 0,35 |

- Rythme : GARDIEN ≈ 2 achats/an, trades de 2 à 3 mois en moyenne ; RAPIDE ≈ 3 à 4 achats/an, trades d'environ 1 à 1,5 mois.
- Robustesse : 100 % des réglages gagnants pour les deux familles sur BTC ; RAPIDE 88 % sur ETH en contrôle.
- **Verdict selon le critère : NON ADOPTÉ** — sur ETH, la famille rapide fait moins bien (contrôle +5 %/an au lieu de +13 %).
  **Sur BTC seul (le marché du bot réel), elle fait mieux sur les deux périodes**, avec moins de perte max.
- Au 30/11/2026 : EMA10 (55 440 €) < EMA30 (59 967 €) et prix < EMA200 → la famille rapide serait aussi en euros.

### Leçons

- Le gain sur BTC est réel sur les deux périodes, mais ne se généralise pas à ETH : risque que ce soit propre à l'histoire récente du BTC.
- Option prudente proposée : faire tourner la version rapide **en simulation en parallèle** du gardien réel pour comparer en direct,
  sans toucher à l'argent réel.
- Le filtre EMA200 reste utile : sans lui, la perte max augmente fortement en 2020-2023.

---

## EXP13 — 01/12/2026 — Heikin Ashi comme système de tendance ou comme signal de sortie

Rapport : `lab/results/EXP13_heikin_ashi.md` · Script : `lab/exp13_heikin_ashi.py`

**Pourquoi :** le propriétaire utilisait Heikin Ashi pour suivre les tendances (or, eToro, début du bot). EXP09 l'avait testé seulement
comme confirmation du jour d'achat (neutre). **Règles fixées avant :** H1 système HA (achat après N bougies HA vertes + prix > EMA 150/200/250,
vente après N rouges, N = 1-3) ; H2 gardien + sortie après N bougies HA rouges (N = 2, 3). **Ajout après coup, signalé comme tel :**
H3 = H2 + rachat seulement sur bougie HA verte (pour ne pas désavantager Heikin Ashi par des rachats immédiats).

### Ce que disent les données (BTC, contrôle 2024-2026 ; gardien : +21 %/an, perte max -34 %, ≈ 2,5 achats/an)

| Règle | Rendement/an | Perte max | Achats/an | Réglages > gardien |
|---|---|---|---|---|
| H1 système Heikin Ashi | -5 % | -45 % | 18 | — (33 % de réglages gagnants) |
| H2 sortie 3 HA rouges | +7 % | -38 % | 28 | 0 % |
| H3 sortie 3 HA rouges + rachat sur HA verte | +12 % | -31 % | 16 | 0 % |

Même constat sur ETH et sur 2020-2023 : 0 % des réglages font mieux que le gardien.

### Leçons

- **Rejeté en règle automatique.** En journalier, les bougies HA changent de couleur trop souvent : 11 à 37 trades/an, donc beaucoup de
  frais et de faux départs, alors que les grandes tendances du BTC durent des mois.
- Heikin Ashi reste un bon **outil visuel** : depuis le 01/12, la bougie HA du jour (couleur, jours consécutifs, mèche basse) est
  **affichée pour information** sur `/gardien/signal` (n'intervient dans aucune décision).

## THUNDER-P0 — 11/12/2026 — Coût du funding des perpétuels pour du day trading

Données : archives publiques Binance (BTCUSDT, ETHUSDT perpétuels), 01/2024 → 11/2026, via `lab/data_funding.py`.
Mesure simple, pas de stratégie testée.

- Funding moyen : **0,0063 % par 8 h** (BTC) et **0,0062 %** (ETH), soit ≈ 6,9 %/an pour un acheteur qui garderait tout le temps.
- En faveur des acheteurs 12 % (BTC) et 14 % (ETH) des jours ; 95 % des jours sous 0,05 %/jour.
- **Leçon :** pour une position tenue quelques heures, le funding (0 à 0,006 %) est ≈ 15 fois plus petit que les frais d'ordre Kraken
  Derivatives (0,10 % l'aller-retour en ordres immédiats). Le coût à surveiller reste frais + glissement.

## EXP14 — 12/12/2026 — THUNDER phase 1 : day trading sur perpétuels BTC/ETH (Kraken Derivatives EU)

Rapport : `lab/results/EXP14_thunder_intraday.md` · Scripts : `lab/exp14_thunder_intraday.py`, `lab/exp14a_marches.py`
Critères fixés AVANT les tests : `docs/thunder/PHASE1_CRITERES.md` (validés par le propriétaire le 12/12).

- **1 080 variantes** (Heikin Ashi, MACD, Connors RSI, Bollinger retour/cassure, cassure d'ouverture, VWAP ×2, momentum ;
  achat seul et achat + vente ; 5 min, 15 min, 1 h ; BTC, ETH), coût 0,14 %/aller-retour + funding réel, fermeture chaque soir.
- **Aucune ne remplit les critères.** 4 / 1 076 positives en contrôle 2024-2026 (niveau du hasard).
- Gain brut moyen par trade ≈ 0 en 5-15 min (-0,001 % à +0,006 %), +0,01 à +0,02 % en 1 h, contre 0,14 % de coût.
- Moins mauvais (non validé) : ETH 1 h cassure Bollinger 30/2,5 achat seul +41,6 % en contrôle, mais voisins perdants (plateau 22 %).
- **Marchés (EXP14a)** : rapport amplitude journalière / coût = 26 (BTC), 33 (ETH, SOL, XRP), **11 (or XAU chez Kraken)**.
  L'or est listé chez Kraken (PF_XAUUSD) mais 2,5-3× moins favorable que les cryptos vis-à-vis des frais.
- **Leçon :** même avec des frais 16-20× plus bas, le day trading court ne laisse aucun avantage net. Plus l'horizon est long,
  moins les frais pèsent. → Pas de phase 2, 0 € engagé.

## EXP15 — 13/12/2026 — Méthode du propriétaire (HA + MA + MACD + Bollinger) et levier, 10 cryptos + or

Rapport : `lab/results/EXP15_levier_proprio.md` · Script : `lab/exp15_levier_proprio.py` · Critères avant : `docs/thunder/EXP15_CRITERES_LEVIER.md`

- **0 stratégie passe l'étape 1** (avantage à levier 1) sur 112 sélections (7 familles, 1 h / 2 h, soir / signal, achat / achat + vente, cryptos en portefeuille, or seul).
- Méthode du propriétaire, cryptos : -70 % (1 h) à -2 % (2 h) en contrôle ; gain brut 0,04-0,16 %/trade contre 0,17 % de coût.
- Or (coûts CFD eToro ≈ 0,03 %) : seul marché où le gain brut dépasse le coût ; méthode +43 à +54 % en 2024-2026 mais l'or a fait +78 % (acheter-garder),
  et la même méthode perdait en 2020-2023 (-7 à -21 %). Pas d'avantage prouvé.
- Levier sur 100 € : cryptos 2 h levier 5 → 7/10 ruinées ; or levier 10 → 625 € en 2024-2026 mais 19 € en 2020-2023 (pertes max 63-89 %).
- **Leçon :** le levier amplifie la tendance du marché et les frais, il ne crée pas d'avantage. Pas d'argent réel.

## EXP16 — 13/12/2026 — L'or en journalier avec la méthode du propriétaire

Rapport : `lab/results/EXP16_or_journalier.md` · Script : `lab/exp16_or_journalier.py` · Critères avant : `docs/thunder/EXP16_CRITERES_OR_JOURNALIER.md`
Données : Yahoo GC=F (or COMEX), journalier 2000 → 11/2026 (nouvel accès `query1.finance.yahoo.com`, accepté par le propriétaire).

- **0 / 14 stratégie passe les 9 critères.**
- Méthode du propriétaire, achat seul : +8 % (2000-2015), **-2 % (2016-2026)** avec frais CFD (0,03 % + 0,02 %/nuit) ; sans frais de nuit +48 % / +24 %.
- Acheter-garder l'or : +287 % / +245 % (sans frais de nuit) ; en CFD +26 % / +55 %. → La méthode fait 10× moins bien que garder ; les frais de nuit mangent l'avantage.
- Levier 5 : 100 € → 29-33 € ; levier 10 : 0 €.
- **Leçon :** l'or a payé par sa tendance de fond ; les CFD ne conviennent pas à une détention longue. Bilan THUNDER (EXP14-16) : aucun avantage mesuré.

## EXP17 — 13/12/2026 — Le forex avec la méthode du propriétaire

Rapport : `lab/results/EXP17_forex.md` · Script : `lab/exp17_forex.py` · Critères avant : `docs/thunder/EXP17_CRITERES_FOREX.md`

- EUR/USD, GBP/USD, USD/JPY, AUD/USD ; journalier 2004-2026 et 1 h 2024-2026 ; coûts CFD 0,017-0,033 % + 0,01 %/nuit.
- **0 / 14 (journalier) et 0 / 28 (1 h) passent les critères.**
- Méthode du propriétaire : journalier achat -19 % (2016-26), achat + vente -29 % ; 1 h -9 %. **Gain brut négatif ou nul avant frais**, 0 paire sur 4 gagnante.
- Levier : journalier levier 10 → 6-14 € ; levier 20 → 0 €.
- **Leçon :** sur ces devises, les signaux de tendance ne marchent pas, même sans frais. Bilan THUNDER EXP14-17 : aucun avantage mesuré.

## EXP18 — 13/12/2026 — L'or en détention longue pour le GARDIEN (laboratoire uniquement)

Rapport : `lab/results/EXP18_or_gardien.md` · Script : `lab/exp18_or_gardien.py` · Critère avant : `docs/thunder/EXP18_CRITERES_OR_GARDIEN.md`
(étude lancée depuis la conversation THUNDER, à reprendre dans la conversation GARDIEN ; aucun changement du bot réel)

- Or en euros 2004-2026 : ×10 (+10,6 %/an), perte max -37 %, 6,5 ans sous l'eau (2012-2019), corrélation BTC 0,08.
- Gardien BTC seul (A) vs 50/50 or gardé (B) / 50/50 rééquilibré (C) / **gardien + parking en or quand il est en euros (D)** :
  **D bat A sur 88 % des réglages** (critère 60 % ✅ ; 2024-26 : +33 %/an, perte max -30 % contre +25 %/an, -34 %) ;
  C : 56 % (échec de peu) mais perte max divisée par 2 (-16 %) ; B : 0 %. Règle du gardien sur l'or (E) : 0 % des réglages battent l'acheter-garder.
- **Test de résistance** (mouvements de l'or depuis son sommet de 2011 plaqués sur 2020-26) : D moins bon que A sur 100 % des réglages.
- **Leçon :** l'or est un bon complément peu corrélé, mais le « parking » ajoute un risque là où le gardien était en sécurité.
  Candidat (D ou C), pas encore adopté. PAXG : statut MiCA à vérifier chez Kraken.

## EXP19 — 13/12/2026 — Relevé eToro du propriétaire + script « AFYH GOLD » rejoué

Analyse : `docs/thunder/ANALYSE_ETORO_ET_AFYH_GOLD_2026-12-13.md` · Rapport : `lab/results/EXP19_afyh_gold.md` · Script : `lab/exp19_afyh_gold.py`

- **Relevé réel (eToro, 11/2022-11/2025)** : 946 positions, résultat -497 $ + -83 $ de frais de nuit. Or en manuel : 429 trades à levier 20,
  61 % de gagnants mais perte moyenne 1,7× le gain moyen (PF 0,94), -119 $ ; **achats +377 $, ventes à découvert -496 $** ;
  mouvement moyen avant frais ≈ 0.
- **Script AFYH GOLD** (Drive « Dernier script gold » : MACD croisement, Connors RSI ×50, cassure Bollinger, Heikin Ashi, 2 sur 4, stop 1,5 ATR)
  rejoué sur PAXG 2020-2026 : -72 % à -100 % ; 0 % des 27 réglages voisins positifs ; levier 20 → 0 €.
- **Leçon :** le relevé réel confirme le laboratoire — pas d'avantage dans les signaux ; le côté achat a profité de la hausse de l'or,
  la vente à découvert et le levier 20 ont fait les pertes.

## EXP20 — 13/12/2026 — « Gardien baissier » sur perpétuels (EXP07 avec les coûts Kraken Derivatives EU)

Rapport : `lab/results/EXP20_gardien_baissier_perp.md` · Script : `lab/exp20_gardien_baissier_perp.py` · Critère avant : `docs/thunder/EXP20_CRITERES_GARDIEN_BAISSIER_PERP.md`

- Côté vendeur sur perpétuel (maker 0,02 %, funding reçu) au lieu de la marge Kraken (≈ 22 %/an) : **REJETÉ, 0 % des réglages améliorés**
  (BTC et ETH, scénarios base / prudent / sévère).
- BTC contrôle : +63 % (contre +9 % avec la marge classique) mais perte max -53 % au lieu de -34 % pour le gardien seul (+66 %).
  Gagne en 2022/2025/2026, perd en 2021/2023 (rebonds).
- **Leçon :** les frais n'étaient pas le seul obstacle ; les rebonds des marchés baissiers aggravent la perte max. Le gardien reste en euros pendant les baisses.

## EXP21 — 13/12/2026 — Taux réels (TIP) et dollar (DXY) comme filtre pour l'or

Rapport : `lab/results/EXP21_or_taux_dollar.md` · Script : `lab/exp21_or_taux_dollar.py` · Critère avant : `docs/thunder/EXP21_CRITERES_OR_TAUX_DOLLAR.md`

- Or gardé (euros, sans frais de nuit) : +9,2 %/an (2004-15), +11,7 %/an (2016-26).
- 4 filtres × 4 durées (1, 3, 6, 12 mois), décision hebdomadaire, 0,40 % par conversion : **tous REJETÉS** (au mieux 1 réglage sur 4).
- **Leçon :** pour l'or, garder bat le filtrage par les taux réels et le dollar ; la relation taux réels / or s'est affaiblie depuis 2022.

## EXP22 — 13/12/2026 — Données de la blockchain (MVRV, Hash Ribbons, réserves des plateformes) pour le GARDIEN

Rapport : `lab/results/EXP22_blockchain_gardien.md` · Script : `lab/exp22_blockchain_gardien.py` · Critère avant : `docs/thunder/EXP22_CRITERES_BLOCKCHAIN_GARDIEN.md`
Source : Coin Metrics (API communautaire gratuite, accès `community-api.coinmetrics.io` ajouté le 13/12, accepté par le propriétaire).

- 4 filtres (veto MVRV > q90, achat si MVRV < 1, Hash Ribbons, bitcoins qui quittent les plateformes) : **tous REJETÉS**
  (0 à 19 % des réglages sur BTC/EUR 2020-2026 ; 0 à 44 % sur BTC/USD 2013-2026).
- Achat en capitulation (MVRV < 1) : plus de rendement sur 2020-2026 en longue période, mais perte max plus profonde (anticipation).
- MVRV au 12/12/2026 : 0,93 (zone de capitulation historique) — information de contexte, pas un signal du gardien.
- **Leçon :** le gardien confirme déjà la tendance ; les données de la blockchain n'apportent pas de meilleur moment de réaction.

## EXP23 — 30/12/2026 — Script AFYH GOLD en achat seulement, filtré par la tendance journalière

Rapport : `lab/results/EXP23_afyh_achat_tendance.md` · Script : `lab/exp23_afyh_achat_tendance.py` · Critères avant : `docs/thunder/EXP23_CRITERES_AFYH_ACHAT_TENDANCE.md`
Demande du propriétaire depuis la conversation GARDIEN (30/12) : « go pour le test au labo dans THUNDER ».

- 8 variantes (15 min / 1 h × filtre prix > EMA200 ou règle du gardien × sortie TP 2R ou suiveur) : **0 passe les critères.**
- Meilleure : 1 h, règle du gardien, TP 2R : **+10 % en 2024-2026** (EXP19 : -72 %), mais **-34 % en 2020-2023**, plateau 0 %, PF 1,05.
- Levier 10 sur 100 € : 8 à 19 € en 2024-2026. Garder l'or : +78 % ; gardien journalier sur l'or : +68 %.
- Vérification Dukascopy (or au comptant) impossible : accès coupé par le fournisseur.
- **Leçon :** achat seul + tendance est la bonne direction (de -72 % à ≈ 0/+10 %), mais l'avantage n'est pas robuste ; la tendance journalière elle-même (garder / gardien) fait bien mieux.
