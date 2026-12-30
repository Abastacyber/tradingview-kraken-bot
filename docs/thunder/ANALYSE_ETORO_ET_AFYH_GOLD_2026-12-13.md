# Analyse du relevé eToro du propriétaire + script « AFYH GOLD » rejoué (EXP19)

**13/12/2026.** Relevé eToro fourni par le propriétaire (5 fichiers identiques, période 01/05/2021 → 12/12/2026, positions de 11/2022 à 11/2025).
Seuls des chiffres agrégés sont repris ici (aucun identifiant de compte). Script : document Drive « Dernier script gold ».
Détail technique : `lab/results/EXP19_afyh_gold.md`, script `lab/exp19_afyh_gold.py`.

## 1. Le bilan du compte (en dollars)

| Poste | Montant |
|---|---|
| Versé (dépôts + transferts) | ≈ 2 458 $ |
| Retiré (retraits + transferts) | ≈ 1 835 $ |
| **Résultat des positions fermées** | **-497 $** |
| Frais de nuit | -83 $ |
| Frais de retrait et de conversion | -57 $ |
| Écart achat/vente payé (déjà inclus dans le résultat) | 353 $ |

946 positions : 465 en **copie de 2 traders** (11/2022 → 02/2023, -27 $) et **481 manuelles** (-470 $).

## 2. L'or en manuel (le cœur de l'activité) : 429 trades, 05/2023 → 11/2025

| Mesure | Valeur |
|---|---|
| Levier | **20 sur tous les trades** ; mise médiane 100 $ → exposition ≈ 2 000 $ |
| Durée | médiane 3 h 30 (la moitié entre 50 min et 17 h) |
| Trades gagnants | **61 %** |
| Gain moyen / perte moyenne | +7,7 $ / **-13,0 $** → profit factor 0,94 |
| Résultat | **-119 $** (+ -75 $ de frais de nuit) |
| Mouvement moyen du prix dans le bon sens, avant frais | **-0,02 %** (≈ zéro) |
| Écart achat/vente payé | 309 $ (≈ 0,0225 % de l'exposition par trade) |

**Achats vs ventes à découvert :**

| | Trades | Résultat | Gagnants |
|---|---|---|---|
| **Achats** | 212 | **+377 $** | 68 % |
| **Ventes à découvert** | 217 | **-496 $** | 55 % |

**Ce qu'on voit :**
1. **Les achats ont gagné, les ventes ont tout reperdu.** 2023-2025 a été une très forte hausse de l'or : vendre à découvert allait
   contre la tendance de fond. Exactement ce que montrent EXP15 et EXP16 (l'achat seul résiste, l'achat + vente perd).
2. **Beaucoup de petits gains, quelques grosses pertes** : 61 % de gagnants mais une perte moyenne presque 2 fois plus grosse que le gain moyen.
   Deux mois ont effacé le reste : 11/2023 (-290 $) et 07/2024 (-286 $), presque uniquement des ventes à découvert pendant des hausses.
   Plusieurs pertes correspondent à un mouvement de -2,5 % à levier 20 = **-50 % de la mise** (le seuil de fermeture automatique).
3. **Les trades sortis à l'objectif ont rapporté** (+275 $ sur 19), ceux fermés à la main ont coûté -514 $ (92 trades) :
   les fermetures manuelles ont surtout servi à couper de grosses pertes, tard.
4. Le mouvement moyen avant frais est nul : comme dans le laboratoire, **les signaux n'ont pas d'avantage mesurable** ; le résultat dépend
   de la tendance de l'or et de la gestion des pertes.

## 3. Le script « AFYH GOLD » retrouvé et rejoué (EXP19)

Retrouvé sur le Drive : **« Dernier script gold »** = indicateur Pine *AFYH GOLD - Signaux manuels (MACD/CRSI/BB + HA, SL/TP/Units)*.
Briques : croisement MACD (12,26,9), Connors RSI qui croise 50, cassure de Bollinger (20, 2), couleur Heikin Ashi ;
signal si **2 briques sur 4** ; stop 1,5 ATR, objectifs 1 R / 2 R, point mort à +1 R puis suiveur 1 ATR ; taille conseillée 130 $ × levier 20.
(Pas de moyenne mobile EMA dans cette version : la 4e brique est le Connors RSI. La méthode « HA + EMA + MACD + Bollinger » a été testée en EXP15-17.)

Rejoué tel quel sur l'or (PAXG) 2020-2026, coûts réels du relevé (0,0225 % + 0,01 % de glissement) :

| Bougies | Sortie | Trades (2024-26) | Gagnants | Gain moyen avant frais | 2024-2026, levier 1 | Levier 20 |
|---|---|---|---|---|---|---|
| 15 min | objectif 2 R ou stop | 13 037 | 30 % | -0,02 % | **-99,9 %** | 0 € |
| 1 h | objectif 2 R ou stop | 3 093 | 32 % | 0,00 % | **-72 %** | 0 € |
| 1 h | stop suiveur seul | 2 849 | 32 % | -0,01 % | -77 % | 0 € |

**0 variante sur 4 ne passe les critères ; 0 % des 27 réglages voisins positifs.** En automatique, le script donne beaucoup trop de signaux
(2 briques sur 4, dont la couleur Heikin Ashi presque toujours vraie) et n'a pas d'avantage avant frais. En manuel, le propriétaire filtrait
(61 % de gagnants), mais le résultat reste négatif.

## 4. Conclusion

- Le relevé réel et le laboratoire disent la même chose : **pas d'avantage dans les signaux**, gains venus de la tendance haussière de l'or
  côté achat, pertes venues des ventes à découvert et du levier 20 (une perte de 2,5 % = la moitié de la mise).
- Ce que le relevé confirme comme **utile** : rester du côté de la tendance de fond (achat sur l'or en 2023-2025), et ne pas utiliser
  un levier qui transforme un petit mouvement en grosse perte.
