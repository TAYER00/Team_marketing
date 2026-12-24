# Team_AI — Équipe d'agents IA marketing (n8n)

Prototype fonctionnel d'une équipe d'agents IA orchestrée par n8n, pour produire du contenu marketing (posts, emails, scripts, fiches) et qualifier des leads, pour des PME/indépendants francophones. Pipeline complet : cadrage → recherche → stratégie → copywriting → storytelling → critique/correction (boucle) → approbation humaine (Telegram) → validation/publication (dry-run par défaut) → analyse des angles gagnants. Erreurs journalisées et alertées globalement.

## Architecture

| # | Workflow | Rôle | ID n8n |
|---|---|---|---|
| 00 | `Team_Orchestrateur_00` | Reçoit la demande (formulaire), orchestre tout le pipeline | `GTcBMGgeT91cGoOx` |
| 01 | `Team_RechercheClient_01` | Extrait douleurs/mots exacts/objections/preuves depuis des verbatims | `XqPT51wI3pEdmuT9` |
| 02 | `Team_Strategie_02` | Positionnement, avatar, angles, ton de marque | `pcwlpbEMSQysH0sZ` |
| 03 | `Team_Copywriter_03` | Accroche, corps, CTA, variantes | `2JNR2YgQnLTKs9Dj` |
| 04 | `Team_Narrateur_04` | Structure storytelling (situation/douleur/déclic/résultat) | `AC7stOS9R6Dz7G8I` |
| 05 | `Team_Critique_05` | Note sur grille (clarté/preuve/accroche/CTA/cohérence) → décision | `XTdFVw00xo4Pzrwn` |
| 06 | `Team_Raffineur_06` | Boucle avec 05 (max 3 tentatives), corrige ou escalade à l'humain | `TcQ1SFnMdhGep0Cu` |
| 07 | `Team_Approbation_07` | Envoie sur Telegram (Approuver/Rejeter/Modifier), attend la réponse | `WjVfHF62cM9RY8Wd` |
| 08 | `Team_Validation_08` | Applique la décision humaine ; publication gatée par `DRY_RUN` | `bUDmwYs1bYF28ChQ` |
| 09 | `Team_Analyste_09` | Planifié quotidien : agrège le score des angles dans `Angles_Gagnants` | `mjA7A61WGzx1JP6V` |
| 10 | `Team_GestionErreurs_10` | Error Trigger global : journalise + alerte Telegram | `AifgwE4TyxF1TIxs` |
| — | `Team_Setup_BDD_util` | **Utilitaire ponctuel** (hors pipeline, voir `CHECKLIST_CONFORMITE.md`) : a créé le Google Sheet. JSON conservé pour reproductibilité, supprimé de l'instance après usage. | — |

Chaque workflow 01-09 a **deux déclencheurs** : `Declencheur Production` (`Execute Workflow Trigger`, utilisé par l'Orchestrateur) et `Declencheur Test` (webhook, utilisé par la suite de tests — voir `/tests`).

### Credentials réutilisées (aucune créée par moi)
- `Google Gemini(PaLM) Api account` — modèle IA de tous les agents (via nœuds `AI Agent` + `Chat Model Gemini` + `Structured Output Parser`, LangChain).
- `Google Sheets account` — base de données partagée (`Team_AI_Database`).
- `Telegram account` — canal d'approbation (07) et d'alerte (10).
- `Facebook Graph account` — publication réelle (08, hors DRY_RUN).
- `Cloudinary account` — disponible mais non utilisée dans ce prototype (pas de génération d'image dans le pipeline texte).

### Base de données
- **Google Sheet `Team_AI_Database`** (id `1jUyGTvdJmWqAupUO7_fPAoFGj_q49VibkGBw7LW7fv8`), onglets : `Runs`, `Recherche`, `Strategie`, `Contenus`, `Angles_Gagnants` (journal append-only), `Erreurs`.
- **Data Table n8n `Team_Config`** (id `lEFhH7UjOl9wNFmF`) — config système sans credential : `TEAM_DRY_RUN`, `TEAM_SEUIL_SCORE` (8), `TEAM_MAX_ITERATIONS` (3), `TEAM_MAX_TOKENS` (8000), `TEAM_SPREADSHEET_ID`, `TEAM_TELEGRAM_CHAT_ID`.

### Mécanismes obligatoires — où les trouver
- **Sorties structurées + retry** : chaque agent (01-06) utilise `Structured Output Parser` + un nœud `Verifier JSON` qui retry une fois puis escalade (`decision: escalade_technique`) si le JSON reste invalide.
- **run_id** : généré en 00 (UUID), propagé à tous les sous-workflows, journalisé dans `Runs`.
- **Seuil de score** : lu dynamiquement dans `Team_Config.TEAM_SEUIL_SCORE` par 05 (pas codé en dur).
- **Boucle de correction** : 06 appelle 05 en sous-workflow, jusqu'à 3 tentatives (`tentative_raffinage`), puis `escalade_humaine`.
- **Approbation humaine obligatoire** avant toute action irréversible : 08 ne publie jamais sans être passé par 07.
- **DRY_RUN** : `Team_Config.TEAM_DRY_RUN=true` par défaut — 08 écrit dans `Contenus` (statut `publie_dry_run`) au lieu d'appeler Facebook Graph API.
- **Gestion d'erreurs globale** : tous les workflows 00-09 ont `settings.errorWorkflow = Team_GestionErreurs_10` (Error Trigger n8n natif).

## Installation
1. n8n ≥ 2.50 avec le package `@n8n/n8n-nodes-langchain` installé (déjà le cas sur cette instance).
2. Credentials déjà configurées : Google Gemini, Google Sheets, Telegram, Facebook Graph (voir ci-dessus).
3. Importer les fichiers de `/workflows/*.json` dans n8n (Import from File), ou ils sont déjà présents sur cette instance aux IDs listés ci-dessus.
4. Renseigner `Team_Config.TEAM_TELEGRAM_CHAT_ID` (actuellement vide — voir plus bas).
5. Activer tous les workflows 00-10 (requis pour que `Execute Workflow` fonctionne entre eux).

## Configurer le chat Telegram (étape manquante)
`TEAM_TELEGRAM_CHAT_ID` est vide — l'étape 07 (approbation) et les alertes de 10 ne peuvent pas encore être testées en conditions réelles. Pour l'obtenir :
1. Envoyer n'importe quel message au bot Telegram créé via @BotFather.
2. Récupérer le `chat.id` depuis la mise à jour reçue (ex. via un Telegram Trigger temporaire, ou `https://api.telegram.org/bot<TOKEN>/getUpdates`).
3. Mettre à jour la ligne `TEAM_TELEGRAM_CHAT_ID` dans la table `Team_Config` (n8n → Data Tables → Team_Config).

## Lancer les tests
```bash
cd tests
python run_tests.py            # tous les tests
python run_tests.py --only 05  # un seul workflow
```
Ces tests appellent les webhooks `Declencheur Test` de chaque workflow avec les fixtures de `/tests/fixtures/`. Ils utilisent de vrais appels Gemini et écrivent réellement dans `Team_AI_Database` (c'est voulu — seules les **publications externes** sont bloquées par DRY_RUN, pas l'écriture en base). Le test du workflow 07 est marqué `SKIP` tant que `TEAM_TELEGRAM_CHAT_ID` n'est pas renseigné.

## Passer de DRY_RUN à la production
1. Vérifier que 07 fonctionne réellement (chat_id configuré, test manuel d'approbation effectué).
2. Dans `Team_Config`, mettre `TEAM_DRY_RUN` à `false`.
3. Adapter le nœud `Publier Facebook` de `Team_Validation_08` à la vraie page/compte du client (ce prototype publie un simple post texte sur `me/feed` — une publication Instagram avec image nécessite le flux conteneur-média déjà utilisé dans vos autres workflows `Publication Instagram - Auto`).

## Limites connues de ce prototype
- Le commentaire humain lors d'un "Modifier" (07/08) n'est pas encore injecté comme instruction prioritaire dans `Team_Raffineur_06` (qui ne voit que les retours du Critique) — amélioration future.
- `Team_Analyste_09` utilise le score du Critique comme proxy de performance, pas de vraies métriques d'engagement externes (à brancher plus tard, ex. Meta Insights).
- La publication réelle (08, hors DRY_RUN) ne couvre que le cas texte simple (Facebook `me/feed`) ; Instagram/visuel sort du périmètre de ce prototype.
- Écritures Google Sheets en rafale (tests lancés très vite l'un après l'autre) peuvent déclencher un 429 "too many requests" transitoire côté API Google — pas un bug logique, juste une limite de débit à connaître en usage intensif.
