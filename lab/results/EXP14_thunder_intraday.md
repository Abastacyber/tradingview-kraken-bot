# EXP14 — ORION THUNDER phase 1 : day trading sur perpétuels BTC / ETH (Kraken Derivatives EU)

**Date : 12/12/2026** · Script : `lab/exp14_thunder_intraday.py` · Critères fixés AVANT : `docs/thunder/PHASE1_CRITERES.md`
Comparaison des marchés : `lab/exp14a_marches.py` (section 2).

## 1. Verdict

**Aucune stratégie ne remplit les critères. Le day trading BTC/ETH n'est pas rentable net de frais, même avec les frais bas des perpétuels Kraken.**

- 1 080 variantes testées (9 familles × réglages voisins × achat seul / achat + vente × 5 min, 15 min, 1 h × BTC, ETH).
- Période de contrôle 2024 → 11/2026, coût 0,14 % par aller-retour : **4 variantes positives sur 1 076** (0,4 %, ce que donne le hasard).
- Les 108 meilleurs réglages (un par famille × mode × horizon × actif, choisis sur l'étude seulement) remplissent :
  C1 rentable 0 · C2 prudent 0 · C3 ≥ 200 trades 101 · C4 gain brut ≥ 2× coût 0 · C5 plateau ≥ 60 % 0 ·
  C6 2 ans sur 3 : 2 · C7 drawdown ≤ 20 % : 6 · C8 mieux que le hasard : 14 (mais tous perdants). **TOUS : 0.**
- Le critère 9 (confirmation sur données Kraken) n'a donc pas lieu d'être.

## 2. Pourquoi : il n'y a presque rien à gagner AVANT les frais

Gain brut moyen par trade (médiane de toutes les variantes, contrôle) :

| | 5 min | 15 min | 1 h |
|---|---|---|---|
| BTC | -0,0001 % | -0,0014 % | +0,014 % |
| ETH | +0,0015 % | +0,0064 % | +0,024 % |

Coût d'un aller-retour : **0,14 %**. L'avantage brut est **6 à plus de 1 000 fois plus petit** que le coût.
Même avec des ordres « limit » (0,04 %), seules 9 % des variantes auraient un gain brut moyen suffisant.
Avec 12 700 trades (5 min) ou 4 700 (15 min) en moins de 3 ans, les frais ruinent le capital (-60 % à -100 %).

**Leçon centrale : plus l'horizon est court, plus le gain par trade est proche de zéro, et les frais deviennent tout le résultat.**
C'est la même conclusion qu'EXP01 (Kraken spot), cette fois avec des frais 16 à 20 fois plus bas : ça ne suffit toujours pas.

## 3. Les « moins mauvais » (non validés)

| Variante | Étude 2020-23 | Contrôle 2024-26 | Trades | Remarque |
|---|---|---|---|---|
| ETH 1 h, cassure Bollinger (30 ; 2,5), achat seul | +182 % | **+41,6 %** (PF 1,12) | 465 | Isolée : ses voisins font -50 % à +1 % ; plateau 22 % |
| BTC 1 h, Connors RSI (5 ; 2), achat seul | +40 % | +2,9 % | 207 | Profit factor 1,07, sous le seuil 1,2 |
| ETH 1 h, cassure Bollinger (20 ; 2,5), achat seul | +309 % | +1,4 % | 493 | — |

Indice intéressant mais **pas une preuve** : ce qui résiste le mieux, ce sont les **cassures en 1 h tenues plusieurs heures**,
c'est-à-dire des stratégies qui se rapprochent du suivi de tendance. C'est cohérent avec EXP02 (le suivi de tendance en
journalier est le seul résultat solide du laboratoire).

Note technique : en 1 h, la variante « cassure d'ouverture 30 min » ne produit aucun trade (une bougie d'1 h ne peut pas
délimiter 30 minutes) ; elle apparaît « meilleure » avec 0 % uniquement parce que toutes les autres perdent en étude.

## 4. Comparaison des marchés (EXP14a) — et l'or

Coût aller-retour = frais taker + écart achat/vente Kraken actuel + glissement. Ratio = amplitude d'une journée / coût.

| Marché (Kraken PF, 12 mois) | Volume 24 h | Amplitude/jour | Coût A-R | **Ratio** |
|---|---|---|---|---|
| SOL | 42 M$ | 5,2 % | 0,157 % | **33** |
| ETH | 42 M$ | 4,8 % | 0,147 % | **33** |
| XRP | 4 M$ | 5,0 % | 0,153 % | **33** |
| BTC | 201 M$ | 3,7 % | 0,142 % | **26** |
| Or (PAXG) | 0,25 M$ | 2,0 % | 0,153 % | **13** |
| **Or (XAU)** | 1,1 M$ | 1,8 % | 0,171 % | **11** |

- **L'or est disponible chez Kraken** (perpétuel PF_XAUUSD, + jetons PAXG / XAUT), mais il bouge **2,5 à 3 fois moins
  par rapport aux frais** que les cryptos, et n'est coté qu'environ 90 % des heures (pauses du marché de l'or).
  Comme le day trading échoue déjà sur BTC/ETH avec un ratio 26-33, il échouerait encore plus sur l'or **chez Kraken**.
- Les mouvements d'une heure sur l'or ont tendance à **revenir en arrière** (autocorrélation -0,04 sur Kraken), ce qui
  correspond au comportement connu de l'or en intraday — à garder pour un éventuel test chez un courtier où l'or coûte moins cher.
- SOL et XRP n'offrent pas mieux qu'ETH : changer de crypto ne règle pas le problème du coût.

## 5. Conséquences pour THUNDER

Conformément à la règle fixée avant les tests : **on ne passe pas en phase 2, on n'engage pas un euro.**
Pistes possibles (décision du propriétaire) :
1. **Horizons plus longs (4 h, swing de 1 à 5 jours) sur perpétuels Kraken**, achat ET vente : le coût devient petit
   devant le mouvement ; c'est là que les indices de la section 3 pointent.
2. **L'or chez un courtier régulé où l'écart est très bas** (CFD or : écart souvent ≈ 0,01-0,03 %) — à vérifier, et à tester
   avec la même méthode, en s'appuyant sur l'expérience du propriétaire.
3. Arrêter THUNDER et concentrer l'effort sur le GARDIEN.
