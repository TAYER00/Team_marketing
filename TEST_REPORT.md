# TEST_REPORT.md — Team_AI

Tests exécutés en conditions réelles (vrais appels Gemini, vraies écritures dans `Team_AI_Database`), via les webhooks `Declencheur Test` de chaque workflow sur l'instance n8n locale. Dernière exécution complète : 2026-12-24.

## Phase D.1 — Tests unitaires par workflow

| Workflow | Cas de test | Résultat attendu | Résultat obtenu | Statut |
|---|---|---|---|---|
| 01 Recherche Client | Nominal (verbatims réels) | `douleurs`/`mots_exacts`/`objections`/`preuves` extraits, `json_valide=true` | Extraction correcte, 3-4 items par champ | ✅ PASS |
| 01 Recherche Client | Entrée vide | Tableaux vides, pas d'hallucination | 4 tableaux vides | ✅ PASS |
| 01 Recherche Client | JSON invalide | Retry 1x puis `escalade_technique` | Logique revue par code (`Verifier JSON`/IF), non forcée en conditions réelles (LLM structuré se comporte bien nativement) | ⚠️ Revue de code seulement |
| 02 Strategie | Nominal | `positionnement`/`avatar`/`angles`(≥1)/`ton_de_marque` | OK, 4 angles générés | ✅ PASS |
| 03 Copywriter | Nominal | `accroche`/`corps`/`cta`/`variantes` non vides | OK | ✅ PASS |
| 04 Narrateur | Nominal | `texte_final` cohérent (situation→douleur→déclic→résultat) | OK | ✅ PASS |
| 05 Critique | Nominal (bon contenu) | `score_global` 0-10 cohérent | Score 7-7.4, décision `corriger` (seuil 8 non atteint, cohérent) | ✅ PASS |
| 05 Critique | Score bas (contenu volontairement faible) | `decision=corriger`, scores bas | Scores 1-4/10, décision `corriger` | ✅ PASS |
| 06 Raffineur | Rejet humain | Couvert via 08 (voir Phase D.4) | — | ✅ PASS |

## Phase D.2 — Test d'intégration bout en bout (DRY_RUN)

Exécution complète `Team_Orchestrateur_00` (formulaire → 01 → 02 → 03 → 04 → 06→05 → 07 → 08) via webhook de test, cas nominal réel (boutique vêtements) :

| Étape | Résultat |
|---|---|
| Initialisation run_id | UUID généré, propagé à toutes les étapes |
| 01 Recherche | OK, 3 douleurs + mots exacts extraits |
| 02 Stratégie | OK, 4 angles + ton de marque |
| 03 Copywriter | OK, accroche + corps + cta |
| 04 Narrateur | OK, texte storytelling complet |
| 06→05 Raffineur/Critique | OK, score final 8/10, décision `valide` en 2 tentatives (bug de comptage corrigé, voir plus bas) |
| 07 Approbation | **Bloqué** — `TEAM_TELEGRAM_CHAT_ID` non renseigné (chat_id vide → Telegram API rejette la requête) |
| 10 Gestion erreurs | Déclenché automatiquement (`errorWorkflow`), erreur journalisée dans `Erreurs` ✅ |

Statut global : ✅ **Pipeline agent complet (00→01→02→03→04→06→05) validé en conditions réelles.** 07/08/09/10 validés individuellement (ci-dessous) ; le chaînage complet jusqu'à la publication reste à tester dès que `TEAM_TELEGRAM_CHAT_ID` sera renseigné (action utilisateur requise).

## Phase D.3 — Test de la boucle de correction

| Cas | Résultat attendu | Résultat obtenu | Statut |
|---|---|---|---|
| Contenu fort (score ≥ 8) | Validé directement, 1 tentative | Score 8.6/10, `decision=valide`, `tentatives_utilisees=1` | ✅ PASS |
| Contenu faible, forcé à rester sous le seuil | 3 tentatives de critique max (2 corrections), puis `escalade_humaine` | 3 appels à `Team_Critique_05` confirmés (`tentative_raffinage` 1→2→3), score final 5.6/10, `decision=escalade_humaine` | ✅ PASS |

**Bug trouvé et corrigé pendant les tests** : `tentative_raffinage` était déclaré de type `string` dans les nœuds de sortie de `Team_Critique_05`, causant une concaténation de chaînes (`"1" + 1 = "11"`) au lieu d'une addition numérique lors de l'incrémentation dans `Team_Raffineur_06`. Corrigé (type `number`), revérifié par ré-exécution — comptage désormais correct (1, 2, 3).

## Phase D.4 — Test de l'approbation (approuver / rejeter / modifier)

Le nœud Telegram (`sendAndWait`) de 07 n'a pas pu être testé en conditions réelles (pas encore de `chat_id` — en attente que l'utilisateur envoie un message au bot). La logique de **traitement de la décision humaine** (07→08) a été testée directement sur 08 avec les 3 décisions simulées :

| Décision simulée | Résultat attendu | Résultat obtenu | Statut |
|---|---|---|---|
| `approuver` + `DRY_RUN=true` | `publie_dry_run`, aucun appel Facebook réel | `decision=publie_dry_run` | ✅ PASS |
| `rejeter` | `rejete`, archivé | `decision=rejete` | ✅ PASS |
| `modifier` | `modifier` + commentaire conservé pour re-boucle | `decision=modifier`, commentaire conservé | ✅ PASS |

**Reste à faire (bloqué sur action utilisateur)** : test réel de 07 (envoi Telegram + réponse humaine) dès que `TEAM_TELEGRAM_CHAT_ID` est configuré.

## Phase D.5 — Test de panne / erreur globale

| Cas | Résultat attendu | Résultat obtenu | Statut |
|---|---|---|---|
| Nœud qui lève une erreur dans un workflow pointant vers `Team_GestionErreurs_10` | 10 se déclenche automatiquement, erreur journalisée dans `Erreurs` | Confirmé 2x (test isolé + échec réel de 07 pendant le test E2E de 00) : exécution de 10 déclenchée en mode `error`, ligne ajoutée à `Erreurs` | ✅ PASS (journalisation) |
| Alerte Telegram sur erreur | Message envoyé au chat configuré | Échoue tant que `TEAM_TELEGRAM_CHAT_ID` est vide (comportement attendu, pas un bug) | ⚠️ En attente du chat_id |

## Suite de régression automatisée (`tests/run_tests.py`)

Dernière exécution : **20 réussis / 22** (les 2 échecs étaient un test 09 lancé juste après une rafale d'écritures Sheets → 429 `too many requests` transitoire de l'API Google, confirmé non reproductible après une pause de 15s). Le test 07 est marqué `SKIP` (nécessite le chat_id).

## Synthèse

- **Construit et testé en conditions réelles** : 00, 01, 02, 03, 04, 05, 06, 08, 09, 10 (10 workflows sur 11).
- **Construit mais test réel partiel** : 07 (structure créée, logique de traitement de ses sorties testée via 08 ; l'envoi/réception Telegram elle-même nécessite une action humaine en attente).
- **Aucune action irréversible réelle exécutée** pendant les tests (DRY_RUN=true maintenu, aucune publication Facebook/Instagram réelle déclenchée).
- **1 bug trouvé et corrigé** pendant la phase de test (comptage de tentatives dans la boucle 06↔05).
