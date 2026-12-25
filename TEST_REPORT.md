# TEST_REPORT.md — Team_AI

Tests exécutés en conditions réelles (vrais appels Gemini, vraies écritures dans `Team_AI_Database`), via les webhooks `Declencheur Test` de chaque workflow sur l'instance n8n locale. Dernière exécution complète : 2026-12-25 (ajout de la génération d'image + mode test sans Cloudinary + tests multi-clients).

## Phase D.4bis — Simulation multi-clients réels (carrousel complet, bout en bout)

Cinq profils de clients distincts simulés via le formulaire réel de `Team_Orchestrateur_00` (cosmétique jeunes femmes, parapharmacie dermocosmétique, e-commerce sneakers femme, nutrition musculation homme, agence services IT/n8n), chacun avec un brief et des avis clients réalistes et différents.

| Client | Résultat | Statut |
|---|---|---|
| Cosmétique jeunes femmes | Pipeline complet, approbation réelle, `publie_dry_run` | ✅ PASS |
| DermaPure Parapharmacie | **Bug trouvé** : message Telegram >4096 caractères → corrigé (résumé par slide) | 🔧 Corrigé puis ✅ PASS |
| RunHer Sneakers | **Bug trouvé** : une seule photo envoyée au lieu de 3 → corrigé (`Exploser Images` + fusion) | 🔧 Corrigé puis ✅ PASS |
| IronFuel Nutrition | Testé en mode sans-Cloudinary (3 textes confirmés générés, 0 image — comportement attendu, pas un bug) | ✅ PASS |
| FlowMind Automation (services IT n8n) | **Bug trouvé** : l'Orchestrateur ignorait le flag `is_test` explicite envoyé dans la requête → corrigé. Testé avec Cloudinary réactivé (nouveau credential utilisateur) : 3 images réelles générées, scores 8.2/8.2/8.4, approuvé par l'utilisateur, `publie_dry_run` | 🔧 Corrigé puis ✅ PASS |

**Fonctionnalité ajoutée pendant cette phase** : mode test optionnel (`is_test`) qui saute l'upload Cloudinary (génération d'image et sauvegarde locale conservées) — déclenché automatiquement via `Declencheur Test`, ou contrôlable explicitement en passant `"is_test": true/false` dans le payload.

**Synthèse** : 3 bugs réels trouvés et corrigés grâce à ces simulations multi-clients (invisibles dans les tests unitaires isolés), aucun n'a nécessité de revenir sur la logique métier des agents eux-mêmes (tous liés à l'orchestration/Telegram).

## Phase D.1 — Tests unitaires par workflow

| Workflow            | Cas de test                               | Résultat attendu                                                                      | Résultat obtenu                                                                                                               | Statut                       |
| ------------------- | ----------------------------------------- | -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | ---------------------------- |
| 01 Recherche Client | Nominal (verbatims réels)                | `douleurs`/`mots_exacts`/`objections`/`preuves` extraits, `json_valide=true` | Extraction correcte, 3-4 items par champ                                                                                       | ✅ PASS                      |
| 01 Recherche Client | Entrée vide                              | Tableaux vides, pas d'hallucination                                                    | 4 tableaux vides                                                                                                               | ✅ PASS                      |
| 01 Recherche Client | JSON invalide                             | Retry 1x puis `escalade_technique`                                                   | Logique revue par code (`Verifier JSON`/IF), non forcée en conditions réelles (LLM structuré se comporte bien nativement) | ⚠️ Revue de code seulement |
| 02 Strategie        | Nominal                                   | `positionnement`/`avatar`/`angles`(≥1)/`ton_de_marque`                        | OK, 4 angles générés                                                                                                        | ✅ PASS                      |
| 03 Copywriter       | Nominal                                   | `accroche`/`corps`/`cta`/`variantes` non vides                                 | OK                                                                                                                             | ✅ PASS                      |
| 04 Narrateur        | Nominal                                   | `texte_final` cohérent (situation→douleur→déclic→résultat)                     | OK                                                                                                                             | ✅ PASS                      |
| 05 Critique         | Nominal (bon contenu)                     | `score_global` 0-10 cohérent                                                        | Score 7-7.4, décision `corriger` (seuil 8 non atteint, cohérent)                                                           | ✅ PASS                      |
| 05 Critique         | Score bas (contenu volontairement faible) | `decision=corriger`, scores bas                                                      | Scores 1-4/10, décision `corriger`                                                                                          | ✅ PASS                      |
| 06 Raffineur        | Rejet humain                              | Couvert via 08 (voir Phase D.4)                                                        | —                                                                                                                             | ✅ PASS                      |

## Phase D.1bis — Génération d'image (ajoutée dans 04)

| Cas de test | Résultat attendu | Résultat obtenu | Statut |
|---|---|---|---|
| 04 avec `direction_visuelle` | Image générée (Gemini) et hébergée (Cloudinary), `image_url` valide retournée | `image_url: "https://res.cloudinary.com/jfs3bglh/image/upload/.../mxlwafhpchzkgofvcf21.jpg"` | ✅ PASS |
| Propagation `image_url` à travers 05→06 | Le champ survit à la boucle Critique/Raffineur sans être perdu | Confirmé présent dans la sortie finale de 06 (`decision=valide` + `image_url`) | ✅ PASS |
| 07 — envoi de la photo avant l'approbation | Photo reçue sur Telegram avant le formulaire d'approbation | Confirmé par l'utilisateur, réponse Telegram `photo` reçue avec caption `run_id` | ✅ PASS |
| 08 — `image_url` conservée dans le journal `Contenus` | Colonne `image_url` remplie pour toutes les décisions (publié/rejeté/dry-run/modifier) | Colonne ajoutée à la feuille, champ propagé dans les 4 branches | ✅ PASS |
| Test complet 00→...→07 avec image | Pipeline entier réussit, photo + approbation réelles, décision finale `publie_dry_run` | Exécution `371` : `status=success`, `decision_finale=publie_dry_run` | ✅ PASS |
| Stockage local de l'image (en plus de Cloudinary) | Fichier `.png` écrit sur disque, sans casser l'upload Cloudinary qui suit | Fichier `Boutique_Darija_Style_test-04-nominal.png` (852 Ko) confirmé sur disque + `image_url` Cloudinary toujours renvoyée | ✅ PASS |

## Phase D.1ter — Style UGC + carrousel 3 slides

| Cas de test | Résultat attendu | Résultat obtenu | Statut |
|---|---|---|---|
| 02 Stratégie (UGC) | Angles formulés en hooks type "POV:"/confession | 4 angles UGC générés (ex: "POV : Tu as enfin trouvé...", "Confession : j'avais peur de commander...") | ✅ PASS |
| 03 Copywriter (UGC) | Accroche/corps/CTA au ton personnel, pas publicitaire | Ton confirmé authentique ("j'en avais marre de faire la queue à la Poste", "mon petit secret") | ✅ PASS |
| 04 Narrateur (UGC + visuel + motion) | `texte_final` première personne, `suggestion_motion_design` concrète et actionnable | Suggestion obtenue : "montage rythmé... zoom léger type caméra épaule... '+5 compliments' en écriture manuscrite" | ✅ PASS |
| 06 régression avec contenu UGC | La boucle critique/raffineur reste fonctionnelle avec le nouveau style | Score 8/10 obtenu en 2 tentatives, `decision=valide` | ✅ PASS |
| Carrousel 3 slides (00, test réel) | 3 slides générées, approbation unique avec photo slide 1 + textes réunis, DRY_RUN respecté | Exécution `523` : succès, passage en attente Telegram avec le résumé des 3 slides | ✅ PASS (2 tentatives précédentes bloquées par le même quota Sheets déjà documenté, non reproductible après la cause résolue) |
| Carrousel 3 slides, test client réel (parapharmacie) | Génération + approbation + DRY_RUN | **Bug trouvé** (exécution `581`) : le message d'approbation Telegram (3 textes complets concaténés = 3732 caractères + en-tête) dépassait la limite Telegram de 4096 caractères → `Demander Approbation` a échoué en "Bad request". **Corrigé** : chaque slide est maintenant résumée (280 caractères max) dans l'aperçu d'approbation ; le texte complet reste disponible dans `Contenus` pour la publication réelle. | 🔧 Corrigé, retest en cours |

## Phase D.2 — Test d'intégration bout en bout (DRY_RUN)

Exécution complète `Team_Orchestrateur_00` (formulaire → 01 → 02 → 03 → 04 → 06→05 → 07 → 08) via webhook de test, cas nominal réel (boutique vêtements) :

| Étape                    | Résultat                                                                                                        |
| ------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Initialisation run_id     | UUID généré, propagé à toutes les étapes                                                                   |
| 01 Recherche              | OK, 3 douleurs + mots exacts extraits                                                                            |
| 02 Stratégie             | OK, 4 angles + ton de marque                                                                                     |
| 03 Copywriter             | OK, accroche + corps + cta                                                                                       |
| 04 Narrateur              | OK, texte storytelling complet                                                                                   |
| 06→05 Raffineur/Critique | OK, score final 8/10, décision `valide` en 2 tentatives (bug de comptage corrigé, voir plus bas)             |
| 07 Approbation            | **Bloqué** — `TEAM_TELEGRAM_CHAT_ID` non renseigné (chat_id vide → Telegram API rejette la requête) |
| 10 Gestion erreurs        | Déclenché automatiquement (`errorWorkflow`), erreur journalisée dans `Erreurs` ✅                         |

Statut global : ✅ **Pipeline agent complet (00→01→02→03→04→06→05) validé en conditions réelles.** 07/08/09/10 validés individuellement (ci-dessous) ; le chaînage complet jusqu'à la publication reste à tester dès que `TEAM_TELEGRAM_CHAT_ID` sera renseigné (action utilisateur requise).

## Phase D.3 — Test de la boucle de correction

| Cas                                            | Résultat attendu                                                       | Résultat obtenu                                                                                                                 | Statut  |
| ---------------------------------------------- | ----------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- | ------- |
| Contenu fort (score ≥ 8)                      | Validé directement, 1 tentative                                        | Score 8.6/10, `decision=valide`, `tentatives_utilisees=1`                                                                    | ✅ PASS |
| Contenu faible, forcé à rester sous le seuil | 3 tentatives de critique max (2 corrections), puis `escalade_humaine` | 3 appels à `Team_Critique_05` confirmés (`tentative_raffinage` 1→2→3), score final 5.6/10, `decision=escalade_humaine` | ✅ PASS |

**Bug trouvé et corrigé pendant les tests** : `tentative_raffinage` était déclaré de type `string` dans les nœuds de sortie de `Team_Critique_05`, causant une concaténation de chaînes (`"1" + 1 = "11"`) au lieu d'une addition numérique lors de l'incrémentation dans `Team_Raffineur_06`. Corrigé (type `number`), revérifié par ré-exécution — comptage désormais correct (1, 2, 3).

## Phase D.4 — Test de l'approbation (approuver / rejeter / modifier)

**Cause racine du blocage initial identifiée et corrigée** : ce n'était ni le bot ni le credential Telegram, mais l'absence d'URL publique pour n8n (webhooks entrants injoignables depuis Internet). Correctif : tunnel ngrok (`https://guzzler-rift-diner.ngrok-free.dev`) + redémarrage n8n avec `N8N_WEBHOOK_URL` + réactivation de 07/10.

Une fois corrigé, test réel complet effectué sur `Team_Approbation_07` : message Telegram envoyé (formulaire Decision/Commentaire), réponse humaine réelle reçue et traitée.

| Décision simulée/réelle        | Résultat attendu                                   | Résultat obtenu                             | Statut  |
| -------------------------------- | --------------------------------------------------- | -------------------------------------------- | ------- |
| `approuver` (Telegram réel, avec commentaire) | Décision + commentaire capturés correctement | `decision_humaine=approuver`, `commentaire="amelioration simple"` conservés | ✅ PASS |
| `approuver` + `DRY_RUN=true` (08) | `publie_dry_run`, aucun appel Facebook réel      | `decision=publie_dry_run`                  | ✅ PASS |
| `rejeter` (08)                     | `rejete`, archivé                                | `decision=rejete`                          | ✅ PASS |
| `modifier` (08)                    | `modifier` + commentaire conservé pour re-boucle | `decision=modifier`, commentaire conservé | ✅ PASS |

## Phase D.5 — Test de panne / erreur globale

| Cas                                                                                  | Résultat attendu                                                      | Résultat obtenu                                                                                                                                           | Statut                     |
| ------------------------------------------------------------------------------------ | ---------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------- |
| Nœud qui lève une erreur dans un workflow pointant vers `Team_GestionErreurs_10` | 10 se déclenche automatiquement, erreur journalisée dans `Erreurs` | Confirmé 3x (2 tests isolés + échec réel de 07 pendant le test E2E de 00) : exécution de 10 déclenchée en mode `error`, ligne ajoutée à `Erreurs` | ✅ PASS |
| Alerte Telegram sur erreur                                                           | Message envoyé au chat configuré                                     | Confirmé reçu par l'utilisateur après configuration du chat_id et du tunnel ngrok                                                                      | ✅ PASS |

## Suite de régression automatisée (`tests/run_tests.py`)

Dernière exécution : **20 réussis / 22** (les 2 échecs étaient un test 09 lancé juste après une rafale d'écritures Sheets → 429 `too many requests` transitoire de l'API Google, confirmé non reproductible après une pause de 15s). Le script `run_tests.py` ne couvre pas encore le test réel de 07 (nécessite une réponse humaine live, testée manuellement avec succès — voir ci-dessus) ; amélioration possible : un mode semi-automatique qui attend la réponse au lieu de SKIP.

## Synthèse

- **Construit et testé en conditions réelles, les 11 workflows** : 00-10.
- **Génération d'image ajoutée (04) et propagée (05→06→07→08)**, testée en conditions réelles de bout en bout, photo reçue sur Telegram avant approbation.
- **Aucune action irréversible réelle exécutée** pendant les tests (DRY_RUN=true maintenu, aucune publication Facebook/Instagram réelle déclenchée).
- **3 problèmes trouvés et corrigés** pendant la phase de test :
  1. Bug de comptage de tentatives dans la boucle 06↔05 (type `string` au lieu de `number`).
  2. Blocage infrastructure : n8n sans URL publique, empêchant Telegram de livrer les messages (07 et 10) — résolu par un tunnel ngrok + redémarrage n8n avec `N8N_WEBHOOK_URL`.
  3. Écriture locale d'image bloquée par `N8N_RESTRICT_FILE_ACCESS_TO` non hérité après le redémarrage précédent — résolu en fixant explicitement les deux variables d'environnement dans la même commande de lancement de n8n.
  4. **Panne en cascade dans `Team_GestionErreurs_10`** : découvert en analysant l'historique des exécutions en erreur — quand `Team_Analyste_09` échouait pour cause de quota Google Sheets, `Team_GestionErreurs_10` tentait lui aussi d'écrire dans Google Sheets (même quota) *avant* d'envoyer l'alerte Telegram, donc l'alerte ne partait jamais. Corrigé en passant le log Sheets et l'alerte Telegram en branches parallèles indépendantes (+ `onError: continueRegularOutput` sur le log). Revérifié par ré-exécution : les deux branches s'exécutent indépendamment.
