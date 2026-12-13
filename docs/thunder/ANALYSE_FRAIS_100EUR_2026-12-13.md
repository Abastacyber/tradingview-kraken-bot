# ORION THUNDER — Analyse des frais avec 100 € (Kraken, eToro, IG)

**13/12/2026** · Recherche web, rien n'a été ouvert ni payé. Les chiffres marqués « à vérifier » doivent être confirmés
dans l'application du courtier (écran d'ordre) avant toute décision.

## 1. eToro : un bot peut-il désormais tout gérer ?

**Oui, c'est devenu possible techniquement.** Au moment du premier projet, eToro n'avait pas d'accès pour les bots. Depuis,
eToro a ouvert une **API publique** (porte d'entrée officielle pour les programmes) :
- elle permet d'**ouvrir et fermer des positions**, de lire le solde et les positions, et de gérer stop-loss / take-profit ;
- il existe un environnement **démo** (argent virtuel) et un environnement **réel** ; chaque clé ne sert qu'à l'un des deux ;
- les clés se créent sur le **site web** eToro (pas l'appli) : Réglages → Trading → Gestion des clés API, sur un **compte vérifié** ;
- limite indiquée : environ 20 ordres par minute (largement suffisant).

Donc ORION / THUNDER pourrait tourner sur Render et passer les ordres chez eToro, comme le GARDIEN le fait chez Kraken.
**À vérifier par le propriétaire** (2 min) : sur eToro web, menu Réglages → Trading, la ligne « API Key Management » apparaît-elle ?
(L'aide eToro parle de clients « éligibles » sans lister les pays ; seule Singapour est limitée à la lecture.)
Aucune clé ne doit être créée sans décision explicite.

**Mais avec 100 €, eToro coince sur les minimums (voir §2).**

## 2. Combien coûte un aller-retour avec 100 € ?

| Plateforme / marché | Coût d'un aller-retour sur 100 € | Frais si on garde la nuit | Taille minimale | Avec 100 € à levier 1 ? |
|---|---|---|---|---|
| Kraken classique (bot GARDIEN) | 0,80 à 1,60 € | 0 | quelques € | Oui, mais trop cher pour des trades fréquents |
| **Kraken perpétuels (cryptos)** | **0,04 à 0,14 €** | funding ≈ 0,01 € par jour | 0,0001 BTC ≈ 4 € | **Oui** |
| Kraken perpétuel or (PF_XAUUSD) | ≈ 0,17 € | funding | petit | Oui (mais l'or y bouge peu face au coût) |
| eToro cryptos | **≈ 2 €** (1 % à l'achat + 1 % à la vente) | 0 (crypto réelle) | 10 $ | Oui, mais **12 à 50 fois plus cher que Kraken perpétuels** → exclu |
| eToro or (CFD) | ≈ 0,01 à 0,03 € | ≈ 0,02 € par nuit (estimation, à vérifier) ; mercredi = ×3 | **1 000 $ d'exposition** | **Non** : il faut un levier ≈ 10 |
| eToro EUR/USD (CFD) | ≈ 0,01 € | frais de nuit | **1 000 $ d'exposition** | **Non** : levier ≈ 10 |
| IG EUR/USD (CFD) | ≈ 0,01 € | frais de nuit | contrat mini ≈ 10 000 € (×0,25 à 0,5) → **2 500 à 5 000 €** | **Non** |
| IG or (CFD) | ≈ 0,01 € | frais de nuit | 0,5 contrat (à vérifier) | Probablement non |
| Interactive Brokers forex | **2 $ minimum par ordre** = 4 € l'aller-retour | — | — | Non |

**Lecture :**
- En euros, les frais paraissent petits partout sauf Kraken classique et eToro crypto. Mais ce qui compte, c'est **le coût en % comparé
  au mouvement attendu** : EXP14 a montré qu'un trade de 5 min à 1 h ne rapporte en moyenne que 0,00 à 0,02 % avant frais.
- **Avec 100 €, seul Kraken perpétuels permet de trader à levier 1.** Le forex et l'or chez eToro ou IG imposent une exposition
  minimale d'environ 1 000 $ (eToro) ou plus (IG) : avec 100 €, cela oblige à un **levier de 10 ou plus**, contraire à la règle
  de sécurité de THUNDER (levier 1 à 2). Une perte de 10 % sur l'or effacerait le capital.
- **Forex / or à levier 1 = capital d'au moins 1 000 € chez eToro.**

## 3. Ce qui reste possible avec 100 €

| Option | Ce que fait le bot | Limite |
|---|---|---|
| **A. Kraken perpétuels, cryptos, bougies 1-2 h** (recommandé) | Tout, automatiquement (API déjà maîtrisée) | Doit d'abord prouver un avantage (EXP15) |
| B. Or / forex chez eToro, **ordres manuels sur alerte** | Le bot envoie une alerte (TradingView / téléphone), le propriétaire passe l'ordre | Minimum 1 000 $ → levier ≈ 10 avec 100 € ; retard d'exécution ; impossible la nuit |
| C. Or / forex chez eToro, **automatique par API** | Tout | Mêmes minimums ; API à confirmer sur le compte ; capital ≈ 1 000 € pour rester à levier 1 |

## 4. Proposition

1. **EXP15 en deux volets, sans rien changer aux critères** (`PHASE1B_PLAN_ET_CRITERES.md`) :
   - volet **Kraken** (10 cryptos, 1-2 h) : seul volet jouable avec 100 € ;
   - volet **forex + or** avec les coûts d'eToro : pour savoir **si ça vaudrait le coup** plus tard avec un capital plus grand.
2. Le propriétaire vérifie sur eToro web si « API Key Management » apparaît (sans créer de clé).
3. Pas de levier 10 sur 100 € : si le volet or/forex est positif, la question du capital (≈ 1 000 €) sera posée à ce moment-là.

## Sources

- eToro API : [aide eToro — API](https://www.etoro.com/help/investing-and-trading/does-etoro-offer-an-api/) ·
  [portail API — démarrer](https://api-portal.etoro.com/getting-started) · [ordres au marché](https://api-portal.etoro.com/core/guides/market-orders) ·
  [créer un ordre (réel)](https://api-portal.etoro.com/api-reference/trading--real/create-an-order) ·
  [FinanceFeeds — lancement des API publiques](https://financefeeds.com/etoro-launches-public-apis-to-power-open-investing-and-ai-driven-innovation/) ·
  [acubic — ce que l'API peut / ne peut pas faire](https://acubic.ai/blog/etoro-api-what-it-can-and-cannot-do)
- eToro frais : [grille des frais](https://www.etoro.com/en/trading/fees/) · [écarts CFD](https://www.etoro.com/trading/fees/cfd-spreads/) ·
  [frais de nuit](https://www.etoro.com/trading/fees/cfd-overnight-fees/) · [frais crypto par paliers](https://www.etoro.com/help/fees-and-charges/how-does-the-tiered-crypto-fee-structure-work/) ·
  [tailles minimales](https://etoro.com/news-and-analysis/etoro-updates/introducing-lower-unified-minimum-trade-sizes)
- IG : [ordres minimum réduits](https://www.ig.com/fr/ordres-minimum-reduits) · [coûts forex](https://www.ig.com/uk/forex-trading-costs) · [API IG](https://www.ig.com/fr/api)
- Interactive Brokers : [commissions forex](https://www.interactivebrokers.com/en/pricing/commissions-spot-currencies.php?re=europe)
- Kraken : `docs/thunder/PHASE0_PLATEFORMES_2026-12-11.md`, `docs/thunder/PHASE1_CRITERES.md`
