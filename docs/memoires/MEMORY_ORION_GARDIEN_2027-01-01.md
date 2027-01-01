# MEMORY — ORION GARDIEN — 01/01/2027 (passation vers une nouvelle conversation)

## Pourquoi une nouvelle conversation
Règle du propriétaire (30/12/2026) : une conversation compactée change de conversation. La conversation « Projet ORION bot de trading —
ORION GARDIEN » (ouverte le 07/11/2026) a été compactée. Le propriétaire a dit « Ouvrir GARDIEN et MENHIR » le 01/01/2027.
→ La nouvelle conversation GARDIEN reprend ici. L'ancienne sera archivée avec son accord.

## État au 01/01/2027
- **Bot réel** (Render `tv-krkn-bot-v2`, branche `feature/orion-protocol-v1`) : MODE RÉEL depuis le 25/11/2026, enveloppe 20 €, **EN EUROS**.
  Aucun ordre depuis la sortie du 06/11/2026.
- **Marché au 31/12/2026** : clôture BTC/EUR 46 866 €. EMA20 45 694 < EMA50 50 019 ; EMA200 59 719. Pas de signal.
  Achat seulement au-dessus de ≈ 60 000 €.
- **Simulations en parallèle** (aucun ordre réel) :
  - gardien (100 €) ;
  - variante rapide EMA10/30 (depuis le 01/12) ;
  - **panier gardien + or 50/50** (depuis le 28/12, `gardien_or.py`, page `/gardien/or`) : rééquilibrage vérifié chaque mois,
    seulement si l'écart dépasse 10 points. La première vérification mensuelle (01/01) n'a rien fait, ce qui est normal.
    PAXG/EUR : 3 373 €.
- **Tests** : 113 PASS. ccxt figé en 4.5.93.
- **Laboratoire** : EXP01 à EXP13 côté GARDIEN, EXP21 (or 50/50). THUNDER : EXP14 à EXP20, EXP22 et EXP23, tous rejetés.
  Prochaine expérience GARDIEN : **EXP24** (take-profit, jamais testé).

## Organisation des projets (voir `docs/BASE_PROJETS.md`)
- **ORION GARDIEN** : cette branche, nouvelle conversation « Projet ORION — ORION GARDIEN (2) ».
- **ORION THUNDER GOLD** : conversation « Projet ORION — THUNDER GOLD », branche `thunder-gold`.
  Elle suit le compte démo eToro sur l'or avec le journal `docs/thunder_gold/JOURNAL_DEMO_ETORO_OR.xlsx`.
- **MENHIR** : conversation « Projet MENHIR — portefeuille Trade Republic (PEA + compte-titres) », branche `menhir`, ouverte le 01/01/2027.
- **AEGIS** : ancien projet sur le Drive, réservoir d'idées.

## En attente du propriétaire
1. Formulaire fiscal **DAC8** (résidence fiscale) dans l'appli Kraken, s'il y en a un. L'échéance était le 01/01/2027 :
   sans réponse après deux rappels et 60 jours, la plateforme doit bloquer le compte.
2. Vérifier que le **PAXG s'achète en euros** dans l'appli Kraken (règles MiCA).
3. Montant de l'enveloppe (versement) : une fonction à coder, avec un GO obligatoire.
   Il faut ≥ 50-100 € pour que l'or soit possible en réel.
4. Alerte « gros mouvement de marché » : en veut-il une ?

## Prochaines actions (nouvelle conversation GARDIEN)
- Au début : récupérer la veille du 03/01/2027 (tâche `trig_01XpYiBBrRqTeStQxWpSLrLb`) et vérifier la santé du bot.
- Suivre les trois portefeuilles simulés (`/gardien/comparaison`).
- Au premier cycle réel (achat, puis stop chez Kraken, puis vente) : le vérifier ensemble.
- Laboratoire : EXP24 (take-profit), critères écrits avant.
- Rappel du 15/01/2027 (`trig_01QmCxQtv1ZUphsgCVjyQowt`) : récupérer son rapport.

## Nouvelle conversation ouverte (01/01/2027, soir)
- **Nouvelle conversation GARDIEN ouverte** ; elle remplace la conversation compactée (session_01KFR9e3ntB1gnZAX1G7Y8xM).
- Santé du bot (lecture seule) : Render en ligne (déploiement 8ceb237 « live » à 20:42 UTC, redémarrage normal), aucune erreur dans les journaux du jour ;
  bougie du 31/12 enregistrée : EN EUROS, clôture 46 866 €.
- Signal recalculé depuis Kraken : EMA20 45 694 € < EMA50 50 019 € ; EMA200 59 719 €. Pas de signal. Variante rapide : EN EUROS aussi
  (EMA10 45 767 € < EMA30 46 830 €). Prix au 01/01 soir : BTC/EUR 46 430 €, PAXG/EUR 3 373 €.
- Le site du bot n'est pas joignable depuis la conversation (réseau) : vérification faite par les journaux Render et l'API Kraken.
- Prochaine action : inchangée (veille du 03/01, attentes du propriétaire, EXP24 take-profit avec critères écrits avant).
