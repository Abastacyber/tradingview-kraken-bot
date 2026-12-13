# ORION THUNDER — Phase 1 bis : positions de quelques heures, plusieurs marchés, plusieurs courtiers

**Rédigé le 13/12/2026, AVANT tout test.** Statut : **proposition à valider par le propriétaire.**
Suite d'EXP14 (le day trading 5 min – 1 h ne laisse aucun avantage net de frais).

## Demande du propriétaire (13/12/2026)

- Positions sur des bougies de **1 h à 2 h** ; le day trading est la limite (pas plus rapide).
- Accepter de **changer de courtier**, tester **d'autres devises** (forex) et **ne pas négliger les autres cryptos** ; l'or reste une piste
  (expérience du propriétaire).

## 1. Courtiers — premier tri (sources en bas, chiffres « à vérifier » avant toute décision)

| Courtier | Marchés | Coût indicatif d'un aller-retour | API pour un bot | Point bloquant avec 100 € |
|---|---|---|---|---|
| **Kraken Derivatives EU** | cryptos (≈ 190 perpétuels), or (PF_XAUUSD) | 0,14 % (crypto) ; or ≈ 0,17 % | Oui, gratuite | Aucun (0,0001 BTC minimum) |
| **IG** (BaFin, bureau à Paris) | forex, or, indices | EUR/USD ≈ 0,6 pip ≈ 0,006 % ; or ≈ 0,3 $ ≈ 0,01 % | **Oui** (REST, compte démo) | Taille minimale des contrats à vérifier |
| **eToro** (déjà connu du propriétaire) | forex, or, cryptos | EUR/USD ≈ 1 pip ≈ 0,01 % ; or ≈ 0,01 % à 0,03 % selon les sources | À vérifier | Frais de nuit, minimums |
| **Interactive Brokers** | forex, or, futures | 0,2 point de base, **minimum 2 $ par ordre** | Oui (complexe) | **2 $ minimum = 2 % d'une position de 100 €** → inadapté pour l'instant |
| XTB | forex, or | bas | **API fermée le 14/03/2025** | Exclu pour un bot |
| Kraken (forex PF_EURUSD) | forex | — | — | Aucun volume échangé → exclu |

**Ce que ça change :** pour le forex et l'or, un courtier CFD comme IG coûte **10 à 20 fois moins cher par aller-retour** que Kraken.
Comme l'or et l'euro-dollar bougent moins, le bon critère reste « mouvement / coût » :
or chez IG ≈ 1,8 % / 0,02 % ≈ **90** (contre 11 chez Kraken et 26 à 33 pour les cryptos chez Kraken) — **à mesurer, pas encore prouvé**.
Contreparties des CFD : levier plafonné (30 sur les grandes devises, 20 sur l'or), **frais de nuit** si la position est gardée le soir.

## 2. Les marchés testés (liste fermée)

- **Cryptos (Kraken PF)** : BTC, ETH, SOL, XRP, DOGE, ADA, LTC, LINK, AVAX, BNB (les plus échangées et un historique 2020-2026).
- **Forex** : EUR/USD, GBP/USD, USD/JPY, AUD/USD.
- **Or** : XAU/USD.

Données : cryptos = archives Binance (accessibles) ; forex et or = Dukascopy (accès ajouté le 13/12, encore instable) — sinon autre source gratuite à trouver.

## 3. Règles de test

- Bougies **1 h et 2 h** (4 h en contrôle de cohérence seulement).
- Deux variantes de durée : **(a) fermeture le soir** (day trading) ; **(b) position gardée jusqu'au signal de sortie** (quelques heures à quelques jours).
- Mêmes 9 familles qu'EXP14 + **croisement de moyennes EMA** et **cassure de Donchian** (seules pistes solides du laboratoire, EXP02).
- Achat seul et achat + vente à découvert. Levier 1 dans les calculs.
- Coûts par aller-retour (base / prudent = doublé) :
  cryptos Kraken 0,14 % + écart propre à chaque crypto ; forex 0,02 % ; or 0,03 % ; frais de nuit 0,02 % par nuit (CFD) ; funding réel (cryptos).
- Étude 2020-2023, contrôle 2024 → 11/2026.

## 4. Critères de réussite (TOUS obligatoires, contrôle 2024-2026)

Les 9 critères d'EXP14 (`PHASE1_CRITERES.md`), **plus une protection contre la chance** due au grand nombre de marchés testés :

10. **La même règle, avec le même réglage, doit gagner sur au moins 60 % des marchés de son groupe**
    (cryptos d'un côté ; forex + or de l'autre). Une stratégie qui ne marche que sur un seul marché doit battre **99 %**
    des stratégies au hasard (au lieu de 95 %).

## 5. Étapes concrètes

| # | Action | Qui | Argent |
|---|---|---|---|
| 1 | Valider ce plan et les critères | Propriétaire | 0 € |
| 2 | Vérifier les vrais coûts chez IG et eToro (écart, frais de nuit, taille minimale, API) | Claude (+ le propriétaire peut lire les écarts réels dans son appli eToro) | 0 € |
| 3 | Télécharger les données (cryptos + forex + or) | Claude | 0 € |
| 4 | Lancer EXP15, rapport clair « rentable ou pas » | Claude | 0 € |
| 5 | Si une stratégie passe tous les critères : simulation en direct 4 à 8 semaines (compte démo du courtier ou simulation Kraken) | Claude + propriétaire | 0 € |
| 6 | Seulement ensuite : micro-réel, perte maximale par jour plafonnée | Décision du propriétaire | ≈ 100 € |

## Sources

- IG — API : [ig.com/fr/api](https://www.ig.com/fr/api) · [Comment utiliser l'API IG](https://ig.com/uk/trading-platforms/trading-apis/how-to-use-ig-api)
- eToro : [écarts CFD](https://www.etoro.com/trading/fees/cfd-spreads/) · [frais de nuit](https://www.etoro.com/trading/fees/cfd-overnight-fees/) · [BrokerChooser — or eToro](https://brokerchooser.com/broker-reviews/etoro-review/xauusd-spread)
- Interactive Brokers : [commissions forex](https://www.interactivebrokers.com/en/pricing/commissions-spot-currencies.php?re=europe)
- XTB : [fin de l'API](https://tradersunion.com/news/brokers-news/show/4215856-xtb-ends-external-api-and/) · [aide XTB](https://www.xtb.com/int/help-center/our-platforms-1/do-you-offer-api-1)
- Kraken : EXP14a (`lab/results/EXP14_thunder_intraday.md`, section 4)
