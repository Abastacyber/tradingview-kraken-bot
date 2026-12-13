# EXP21 — Taux réels et dollar comme filtre pour l'or (laboratoire)

**Rédigé le 13/12/2026, AVANT tout test.** GO du propriétaire : « Lance le test des taux réels et du dollar pour l'or ».
Première piste « hors prix » de la liste du 13/12 (données qui ne sont pas calculées à partir du prix de l'or).
Laboratoire uniquement ; utile ensuite à la conversation GARDIEN (or en détention longue).

## Idée

L'or monte souvent quand **les taux d'intérêt réels baissent** (garder de l'or coûte moins cher que garder une obligation) et quand
**le dollar faiblit**. Filtre : détenir l'or seulement quand ces vents sont favorables, sinon rester en euros.

## Données (Yahoo Finance, journalier)

- Or en euros : GC=F ÷ EUR/USD (comme EXP18). Support simulé : PAXG / or sans frais de nuit, **0,40 % par conversion**, garde 0,12 %/an.
- Taux réels : **fonds TIP** (obligations américaines indexées sur l'inflation, cours ajusté) — approximation : TIP qui monte = taux réels qui baissent.
- Dollar : **indice DXY** (DX-Y.NYB).
- Étude 2004-2015 · contrôle 2016 → 11/2026.

## Règles (décision une fois par semaine, à la clôture du vendredi, exécution le lundi)

- **F1 taux** : or si le rendement du TIP sur N jours de bourse > 0, sinon euros.
- **F2 dollar** : or si le rendement du DXY sur N jours < 0, sinon euros.
- **F3 au moins un** : or si F1 OU F2.
- **F4 les deux** : or si F1 ET F2.
- N = 21, 63, 126, 252 jours (1, 3, 6, 12 mois) = réglages voisins.

## Référence et critère

Référence : **or acheté et gardé** (mêmes frais). Une variante est **acceptée** si, pour **au moins 3 réglages N sur 4**,
son rapport rendement annuel ÷ |perte maximale| est **meilleur que l'or gardé en étude ET en contrôle**,
et si elle reste encore meilleure avec des frais doublés (0,80 %) pour le réglage de 63 jours. Exposition (part du temps en or) affichée.
