# EXPÉRIENCE 07 — Gardien baissier (vente à découvert) (2026-11-30)

16 réglages EMA voisins + filtre EMA200, journalier, stop suiveur 12 ATR des deux côtés, levier 1.
Coûts de marge Kraken : BTC 0,01 % + 0,01 %/4 h ; ETH 0,02 % + 0,02 %/4 h (hypothèse prudente).

## Comparaison (médiane des 16 réglages)

| marché | frais | période | version | rendement médian % | perte max médiane % | rendement ÷ perte max | % réglages : meilleur ratio |
|---|---|---|---|---|---|---|---|
| BTC | limit 0,40 % | étude 2020-2023 | gardien seul (long) | 451.0 | -38.6 | 11.78 | — |
| BTC | limit 0,40 % | étude 2020-2023 | gardien + baissier | 238.5 | -66.0 | 3.64 | 0 |
| BTC | limit 0,40 % | contrôle 2024-2026 | gardien seul (long) | 71.3 | -33.6 | 2.18 | — |
| BTC | limit 0,40 % | contrôle 2024-2026 | gardien + baissier | 9.1 | -56.3 | 0.17 | 0 |
| BTC | immédiat 0,80 % | étude 2020-2023 | gardien seul (long) | 414.4 | -41.1 | 10.34 | — |
| BTC | immédiat 0,80 % | étude 2020-2023 | gardien + baissier | 196.2 | -68.0 | 2.91 | 0 |
| BTC | immédiat 0,80 % | contrôle 2024-2026 | gardien seul (long) | 60.1 | -35.4 | 1.79 | — |
| BTC | immédiat 0,80 % | contrôle 2024-2026 | gardien + baissier | -3.4 | -58.6 | -0.06 | 0 |
| ETH | limit 0,40 % | étude 2020-2023 | gardien seul (long) | 1066.1 | -49.9 | 21.36 | — |
| ETH | limit 0,40 % | étude 2020-2023 | gardien + baissier | 218.4 | -83.6 | 2.63 | 0 |
| ETH | limit 0,40 % | contrôle 2024-2026 | gardien seul (long) | 42.6 | -44.1 | 1.04 | — |
| ETH | limit 0,40 % | contrôle 2024-2026 | gardien + baissier | 33.8 | -55.0 | 0.6 | 0 |
| ETH | immédiat 0,80 % | étude 2020-2023 | gardien seul (long) | 941.9 | -49.9 | 18.87 | — |
| ETH | immédiat 0,80 % | étude 2020-2023 | gardien + baissier | 174.8 | -85.4 | 2.04 | 0 |
| ETH | immédiat 0,80 % | contrôle 2024-2026 | gardien seul (long) | 34.4 | -45.6 | 0.76 | — |
| ETH | immédiat 0,80 % | contrôle 2024-2026 | gardien + baissier | 21.5 | -57.5 | 0.39 | 0 |

## Année par année (réglage 20/50, ordres limit, rendement %)

Note : 2020 commence en juillet pour les stratégies (chauffe de l'EMA200).

| marché | version | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|
| BTC | gardien seul | 126 | 86 | -7 | 39 | 89 | -2 | 9 |
| BTC | gardien + baissier | 126 | 22 | 17 | -27 | 27 | 3 | -4 |
| BTC | acheter et garder | 261 | 69 | -63 | 148 | 125 | -18 | -9 |
| ETH | gardien seul | 159 | 357 | -9 | 14 | 45 | 34 | 7 |
| ETH | gardien + baissier | 159 | 150 | 4 | -38 | 22 | 52 | 6 |
| ETH | acheter et garder | 403 | 440 | -66 | 86 | 51 | -22 | -22 |
