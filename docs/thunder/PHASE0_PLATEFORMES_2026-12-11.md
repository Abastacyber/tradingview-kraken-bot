# ORION THUNDER — Phase 0 : quelles plateformes à frais bas depuis la France ?

**Date : 11/12/2026** · Aucun compte ouvert, aucune clé API, 0 € engagé.
Méthode : recherche web (sources listées en bas). Plusieurs sites (AMF, investing.com, financemagnates, futures.kraken.com)
sont bloqués par le réseau de l'environnement : quand un chiffre n'a pas pu être vérifié sur la source officielle, c'est écrit **« à vérifier »**.

---

## 1. Les 4 choses à retenir

1. **Les « perpétuels » sont désormais encadrés en France.** L'AMF a étendu le 19/11/2026 (publication rapportée le 03/12/2026)
   ses règles CFD aux contrats perpétuels crypto pour les particuliers :
   levier **10 maximum** sur BTC/ETH (marge initiale 10 %) si le contrat se négocie sur une plateforme « qualifiante »,
   sinon **levier 2** (marge 50 %) ; **pas de solde négatif possible** ; **fermeture automatique** si la marge tombe trop bas ;
   **aucun bonus/cadeau** pour attirer les clients. Pour nous, ça ne change rien : THUNDER prévoit un levier 1 à 2.
2. **Une licence crypto MiCA ne suffit pas pour les contrats à terme** : il faut une licence d'entreprise d'investissement **MiFID II**.
   → Binance, Bybit EU, Bitget ne proposent pas de contrats à terme aux particuliers français (Bitget a même quitté la France le 31/03/2026,
   Binance n'accepte plus de nouveaux clients français depuis le 01/07/2026 d'après plusieurs sources).
3. **Trois plateformes sérieuses et régulées proposent des contrats à terme crypto aux particuliers de l'UE :**
   **Kraken Derivatives EU** (Chypre, CySEC), **Coinbase Futures EU** (Chypre, CySEC, lancé le 09/03/2026, France incluse),
   **OKX X-Perps** (Malte, MFSA, lancé le 15/04/2026). Gemini a une licence MiFID (Malte) mais je n'ai pas trouvé de preuve que l'offre soit ouverte.
4. **Le funding (frais de financement des perpétuels) est négligeable pour du day trading.** Mesuré sur les archives publiques Binance
   2024 → nov. 2026 : en moyenne **0,006 % toutes les 8 h** pour BTC et ETH (≈ 6,9 %/an), payé par les acheteurs la plupart du temps
   (12-14 % des jours il est en faveur des acheteurs). Une position tenue quelques heures paie 0 à 0,006 % : 15 fois moins que les frais d'ordre.
   Le vrai coût reste **les frais d'ordre + le glissement**.

---

## 2. Tableau comparatif

Coût aller-retour = frais d'achat + frais de vente, hors glissement (le glissement = écart entre le prix voulu et le prix obtenu).

| | **Kraken Derivatives EU** | **Coinbase Futures EU** | **OKX X-Perps (EU)** | Kraken spot (actuel) | **Courtier forex (IG / Interactive Brokers)** |
|---|---|---|---|---|---|
| Régulateur | CySEC (Chypre), MiFID — Payward Europe Digital Solutions (CY), licence 342/17 | CySEC (Chypre), MiFID | MFSA (Malte), MiFID | MiCA (Irlande) | IG : BaFin (Allemagne) · IBKR : Banque centrale d'Irlande |
| Accessible depuis la France | Oui (UE) — confirmer à l'ouverture | **Oui, France citée** | UE/EEE entier annoncé ; France non citée explicitement → à vérifier | Oui | Oui |
| Produit | Perpétuels BTC, ETH (+ beaucoup d'autres) | « Perpétuel-style » (échéance 5 ans, funding horaire) + mensuels/trimestriels | « Perpétuel-style » (échéance 5 ans) | Achat-vente classique | CFD EUR/USD etc. |
| Frais palier 1 | **0,02 % maker / 0,05 % taker** (< 2,5 M$ / 30 j) | « à partir de 0,02 % » + frais de bourse/compensation → à vérifier | non trouvés → à vérifier | 0,40 % / 0,80 % | Spread EUR/USD ≈ 0,6-0,9 pip (IG) ; ≈ 0,1-0,2 pip + commission (IBKR) |
| Coût aller-retour | **0,04 % (limit) à 0,10 % (immédiat)** | ≥ 0,04 % | ? | 0,80 % à 1,60 % | ≈ 0,01 % (IG) ; moins chez IBKR |
| Funding | Toutes les heures sur Kraken ; ordre de grandeur mesuré ≈ 0,006 %/8 h | Horaire | Oui | — | Frais de nuit (swap) si position gardée la nuit |
| Levier max (particulier FR) | 10 (règle AMF) | 10 sur BTC/ETH | 10 | 1 | 30 sur paires majeures |
| Minimum | Petits contrats (≈ 0,0001 BTC) → à vérifier | Contrat « nano » → à vérifier | à vérifier | Quelques € | Faible |
| API | Oui, gratuite (ccxt la gère) | Oui (Advanced Trade) | Oui | Oui (bot GARDIEN) | IG : oui · IBKR : oui (plus complexe) |
| Données historiques gratuites | Oui : bougies et historique du funding via l'API publique (limitée en débit) | Partiel | Oui | Oui | Payant/limité selon courtier |
| Protection solde négatif | Oui (obligatoire) | Oui | Oui | — | Oui |

**Le chiffre qui compte :** passer de Kraken spot à Kraken Derivatives EU divise le coût d'un aller-retour par **16** (ordres immédiats : 1,60 % → 0,10 %)
ou par **20** (ordres limit : 0,80 % → 0,04 %). Le forex est encore 5 à 10 fois moins cher par aller-retour,
**mais l'euro-dollar bouge aussi beaucoup moins que le bitcoin** : le bon critère est « coût / mouvement moyen », à mesurer en phase 1.

---

## 3. Fiscalité française (résumé, à faire confirmer par un comptable)

- **Achat-vente de crypto (spot)** : flat tax **31,4 %** depuis le 01/01/2026 (12,8 % impôt + 18,6 % prélèvements sociaux),
  formulaire **2086**, seulement quand on revient en euros ; seuil de 305 € de cessions par an.
- **Contrats à terme (futures/perpétuels sur une plateforme MiFID, réglés en argent)** : en principe ce sont des
  **« instruments financiers à terme »** (article 150 ter du Code général des impôts), pas des crypto-actifs au sens fiscal.
  Gains imposés à la flat tax (31,4 %) ; déclaration directe sur la 2042 (pas de 2086) ; les pertes s'imputent sur les gains de même nature
  pendant 10 ans. **Point à vérifier avec un professionnel** — je n'ai pas trouvé de source officielle 2026 qui le confirme pour les perpétuels crypto.
- **Comptes à l'étranger** : un compte Kraken/Coinbase/OKX doit être déclaré chaque année (formulaire **3916-bis** pour les comptes crypto,
  3916 pour un compte-titres/courtier étranger). Amende si oublié.
- Si l'activité devient très fréquente et organisée, l'administration peut requalifier en activité professionnelle (BNC) : improbable à petite échelle.

---

## 4. Recommandation pour la phase 1

**Plateforme : Kraken Derivatives EU. Marchés : perpétuels BTC/USD et ETH/USD (PF_XBTUSD, PF_ETHUSD).**

Pourquoi : même entreprise que le bot GARDIEN (le propriétaire connaît), frais palier 1 publiés et parmi les plus bas,
régulée MiFID dans l'UE, API gratuite déjà gérée par `ccxt`, historique gratuit des prix et du funding.
Coinbase Futures EU = plan B (France explicitement incluse) ; OKX = plan C (frais à confirmer).

**Hypothèses de coût pour le laboratoire (à fixer AVANT les tests) :**
- Scénario « immédiat » : 0,05 % par ordre + 0,02 % de glissement = **0,14 % par aller-retour**.
- Scénario « limit » : 0,02 % par ordre, sans glissement mais avec un risque de ne pas être exécuté = **0,04 % par aller-retour**.
- Scénario « prudent » (frais doublés) : **0,28 % par aller-retour** — une stratégie doit rester positive ici pour être retenue.
- Funding : historique réel, appliqué à chaque heure de détention.

**Comparaison forex (en option, phase 1 bis)** : même batterie de tests sur EUR/USD avec un coût de 0,01 %/aller-retour,
si on trouve une source de données gratuite accessible.

**Point technique :** l'adresse `futures.kraken.com` (données historiques des perpétuels Kraken) est **bloquée** par le réseau de l'environnement Claude.
Deux possibilités : (a) autoriser cette adresse dans les réglages de l'environnement ; (b) démarrer avec les données déjà utilisées
par le laboratoire (archives publiques Binance, accessibles), car les prix des perpétuels suivent ceux du marché classique à quelques
centièmes de % près. Je recommande de commencer par (b) puis vérifier avec (a).

---

## 5. Questions pour le propriétaire

1. **Capital envisagé à terme pour THUNDER ?** (100 € ? 500 € ? 2 000 € ?) — cela fixe l'objectif réaliste en % par jour.
2. **Plateforme pour la phase 1 : d'accord pour Kraken Derivatives EU ?** (on ne fait que des calculs, aucun compte à ouvrir).
3. **Faut-il ajouter le forex (EUR/USD) en comparaison** dès la phase 1, ou rester d'abord sur BTC/ETH ?
4. **Autoriser `futures.kraken.com` dans l'environnement Claude** pour récupérer les vraies données Kraken (je peux faire la demande, il suffira de cliquer « accepter ») ?

---

## Sources

- AMF et perpétuels : [Finance Magnates](https://www.financemagnates.com/forex/frances-amf-brings-crypto-perpetual-futures-under-retail-cfd-rules/) ·
  [Invezz / TradingView](https://www.tradingview.com/news/invezz:49ee2f466094b:0-amf-caps-leverage-on-crypto-perpetuals-sold-to-french-retail-investors/) ·
  [LeapRate](https://www.leaprate.com/regulation/frances-amf-reportedly-extends-retail-cfd-rules-to-crypto-perpetuals/) ·
  [orwl.fr](https://www.orwl.fr/en/crypto-perpetual-futures-france/) (texte officiel AMF non lu : site bloqué)
- Kraken : [support Kraken — frais dérivés EEE (lu le 11/12, MAJ 30/10/2026)](https://support.kraken.com/in/articles/fees-for-derivatives-trading-eea) ·
  [grille des frais](https://www.kraken.com/features/fee-schedule#futures) · [Investing.com — Kraken Futures EU](https://www.investing.com/brokers/reviews/kraken-futures-eu/) ·
  [perpfinder — statut MiCA](https://perpfinder.com/mica/kraken) · [API : historique du funding](https://docs.kraken.com/api/docs/futures-api/trading/historical-funding-rates) ·
  [API : bougies](https://docs.kraken.com/api-reference/candles/market-candles)
- Coinbase : [Cointelegraph](https://cointelegraph.com/news/coinbase-perpetual-futures-contracts-europe-esma) · [BeInCrypto](https://beincrypto.com/coinbase-regulated-futures-europe-launch/)
- OKX : [Business Wire (communiqué OKX)](https://www.businesswire.com/news/home/20260415510125/en/OKX-Launches-X-Perps-in-Europe-MiFID-Regulated-Crypto-Derivatives-with-up-to-10x-Leverage)
- Gemini : [blog Gemini — licence MiFID II](https://www.gemini.com/en-GB/blog/gemini-has-obtained-its-mifid-ii-license)
- Bybit / Bitget / Binance : [cryptoactu — Bybit](https://cryptoactu.com/avis/bybit/) · [cryptoactu — Bitget](https://cryptoactu.com/avis/bitget/) ·
  [cryptoactu — Binance](https://cryptoactu.com/avis/binance/) · [cryptoreflex — MiCA juillet 2026](https://www.cryptoreflex.fr/etudes/mica-juillet-2026-etat-des-lieux)
- Forex : [BrokerChooser — spread IG](https://brokerchooser.com/fr/broker-reviews/ig-review/ig-eurusd-spread) ·
  [BrokerChooser — spread IBKR](https://brokerchooser.com/fr/broker-reviews/interactive-brokers-review/interactive-brokers-eurusd-spread)
- Fiscalité : [Blockpit — PFU 31,4 %](https://www.blockpit.io/tax-guides/impot-crypto-france) · [Wag3s](https://wag3s.io/blog/france-crypto-tax-guide)
- Funding mesuré : archives publiques Binance (`data.binance.vision`, BTCUSDT et ETHUSDT, 01/2024 → 11/2026), via `lab/data_funding.py`.
