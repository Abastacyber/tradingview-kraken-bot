# Passation — ORION THUNDER GOLD (30/12/2026)

## D'où on part
- **ORION THUNDER** (11/12 → 30/12/2026) est **renommé ORION THUNDER GOLD** par le propriétaire. La conversation THUNDER est archivée.
  Tout son historique reste sur la branche `orion-thunder` ; la nouvelle branche `thunder-gold` en est la suite.
- Les acquis du labo THUNDER :
  - EXP14 à EXP20 : aucune stratégie rapide n'est rentable net de frais, ni en crypto, ni en forex, ni sur l'or.
  - EXP19 : le script AFYH GOLD (MACD, Connors RSI, Bollinger, Heikin Ashi) est rejeté.
  - **EXP23** : AFYH GOLD en achat seul avec tendance journalière est rejeté.
    - Meilleure variante (1 h, règle du gardien, objectif 2R) : +10 % en 2024-2026, mais −34 % en 2020-2023.
    - Pour comparer, garder l'or a fait +78 % en 2024-2026.
- Relevé eToro réel du propriétaire (2023-2025, or, levier 20) : −119 $ et −75 $ de frais de nuit ; achats +377 $, ventes à découvert −496 $.

## Le projet THUNDER GOLD
- **Objectif :** s'entraîner au day trading de l'or sur le **compte DÉMO eToro** (argent virtuel), avec des règles écrites avant
  et un **journal chiffré** : `docs/thunder_gold/JOURNAL_DEMO_ETORO_OR.xlsx`.
  Le but est de mesurer si le filtrage humain fait mieux que le labo, avec des chiffres et non une impression.
- **Règles de la démo** (feuille « Mode d'emploi ») :
  - achat seulement ;
  - tendance journalière : clôture > EMA200 et EMA20 > EMA50 ;
  - signal AFYH sur bougies 1 h, 2 briques sur 4 ;
  - stop 1,5 ATR, objectif 2R ;
  - taille « comme en vrai » : 100 $ × levier 10 ;
  - 3 trades par jour au maximum ; arrêt pour la journée après 2 pertes.
- **Point d'étape** : après au moins 50 trades ET 2 mois. Critères :
  - total net positif ;
  - profit factor ≥ 1,2 ;
  - ≥ 90 % de trades « règles respectées » ;
  - pire baisse du cumul < 30 % du capital de référence.

  La feuille « Bilan » les calcule toute seule. Même si tout est vert, **pas d'argent réel sans GO** du propriétaire.
- **Nom :** « THUNDER GOLD » choisi par le propriétaire le 30/12. Il a dit « nous trouverons un nom » : le nom peut encore changer.

## Ce que la conversation THUNDER GOLD fait
1. Accueillir le propriétaire et lui expliquer simplement le journal : où remplir, quoi noter, comment lire le bilan.
2. Quand il envoie son journal rempli (fichier ou captures), analyser les trades : respect des règles, résultat en R, comparaison au labo.
3. Garder la mémoire datée `docs/memoires/MEMORY_ORION_THUNDER_GOLD_AAAA-MM-JJ.md` à chaque fin de séance, et tenir `docs/BASE_PROJETS.md` à jour.
4. Ne jamais pousser sur `feature/orion-protocol-v1`. Ne jamais toucher au bot réel. Aucune clé eToro.

## Projets voisins (voir `docs/BASE_PROJETS.md`)
- ORION GARDIEN : bot réel Kraken (20 €), conversation séparée.
- MENHIR : compte-titres et PEA sur Trade Republic, conversation à ouvrir.
- AEGIS : ancien projet sur le Drive.
