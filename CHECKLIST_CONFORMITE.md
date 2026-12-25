# CHECKLIST_CONFORMITE.md — Team_AI

## 1. Nommage et numérotation (contrainte n°1)
- [x] Tous les workflows du pipeline portent le préfixe `Team_` suivi d'un numéro d'ordre à deux chiffres (`00` à `10`), reflétant l'ordre d'exécution.
- [x] **Exception documentée** : `Team_Setup_BDD_util` (pas de numéro) — utilitaire d'infrastructure ponctuel, exécuté une seule fois pour créer le Google Sheet `Team_AI_Database`, puis **supprimé de l'instance n8n** (son JSON reste dans `/workflows/` pour reproductibilité). Il ne fait pas partie du pipeline d'exécution d'une demande client, donc la numérotation séquentielle ne s'applique pas à lui — mais le préfixe `Team_` est respecté.

## 2. Credentials (contrainte n°2)
- [x] Aucune credential n'a été créée automatiquement. Audit initial (Phase A) : seules `Facebook Graph account`, `Cloudinary account`, `Google Gemini(PaLM) Api account` existaient.
- [x] Deux credentials manquantes (`Telegram`, `Google Sheets`) ont été identifiées comme bloquantes et **créées par l'utilisateur lui-même**, jamais par moi, conformément à la contrainte « arrête-toi et demande-moi, ne devine pas ».
- [x] Toutes les credentials sont référencées par ID/nom existant dans les JSON de workflow — aucun secret (token, clé API) n'est écrit en clair dans les fichiers JSON, les prompts, les fixtures ou ce dépôt. Les credentials n8n stockent elles-mêmes les secrets de façon chiffrée côté n8n ; les JSON exportés ne contiennent que `{"id": "...", "name": "..."}`.
- [x] La clé API n8n utilisée pour construire/tester (fournie par l'utilisateur en conversation) n'a été écrite dans aucun fichier du projet — utilisée uniquement en variable d'environnement shell éphémère pendant les appels `curl`.

## 3. Tests (contrainte n°3)
- [x] Chaque workflow 01-10 a été testé avec des fixtures (`/tests/fixtures/*.json`) avant d'être considéré terminé — voir `TEST_REPORT.md`.
- [x] **Aucun envoi réel (email, publication) pendant les tests.** `TEAM_DRY_RUN=true` a été maintenu pendant toute la phase de test ; le test « approuver » de 08 confirme qu'il écrit dans le journal (`publie_dry_run`) au lieu d'appeler Facebook Graph API.
- [x] Le seul test externe réellement exécuté est l'écriture dans **la base de données du projet** (`Team_AI_Database`, `Team_Config`) — explicitement hors du périmètre « action externe irréversible » de la contrainte n°3 (c'est la mémoire partagée du système, pas une publication).
- [x] Le test réel de l'envoi Telegram (07) a été exécuté avec succès : message envoyé, réponse humaine reçue et correctement interprétée (`decision_humaine=approuver` + commentaire). Nécessitait de résoudre un blocage d'infrastructure (n8n sans URL publique) via un tunnel ngrok — voir `README.md` et `TEST_REPORT.md`.

## 4. Sécurité — approbation humaine (contrainte n°4)
- [x] `Team_Validation_08` n'exécute jamais `Publier Facebook` (action irréversible) sans être passé par `decision_humaine=approuver`, elle-même produite uniquement par `Team_Approbation_07` (humain réel sur Telegram).
- [x] Même en cas d'escalade automatique (`escalade_humaine` après échec de la boucle qualité), le contenu passe systématiquement par 07 avant 08 — jamais de publication auto-approuvée par l'IA elle-même.

## 5. Workflows existants non touchés (contrainte n°5)
- [x] Aucun des 11 workflows préexistants sans préfixe `Team_` (`Onboarding client - Usine a contenu`, `Usine a contenu - Multi-client`, `Publication Instagram - Auto` ×2, `Tunnel de vente - Qualification auto`, `Pack Lancement COD - Materiel client`, `Appliquer decision validation`, `Publier sur Instagram - Contenu valide`, `Publication Instagram - Test`, `Gestion erreurs - Usine a contenu`, `My workflow`) n'a été modifié, activé/désactivé ou supprimé.
- [x] Les Data Tables préexistantes (`generation_errors`, `content_calendar`, `clients`, `veille_comptes`, `pack_lancement_materiel`, `leads`) n'ont pas été lues au-delà de l'audit, ni modifiées.
- [x] Le nouveau projet `Team_AI` est entièrement indépendant du système existant (confirmé avec l'utilisateur en Phase A) ; une seule base de données neuve (`Team_AI_Database`, `Team_Config`) a été créée pour lui.

## Mécanismes obligatoires
- [x] Sorties structurées validées par schéma (Structured Output Parser) sur chaque agent 01-06.
- [x] Retry puis escalade humaine/technique si JSON invalide (logique implémentée et revue, voir limite notée dans TEST_REPORT.md).
- [x] Mémoire partagée unique (Google Sheets + Data Table config).
- [x] Routage par nœuds IF selon score/décision.
- [x] Seuil configurable (`TEAM_SEUIL_SCORE=8`, lu dynamiquement, pas codé en dur).
- [x] `run_id` unique par exécution, propagé et journalisé à chaque étape (`Runs`).
- [x] Sous-workflows appelés via `Execute Workflow` avec entrées/sorties documentées (ce README + prompts).
- [x] Limite d'itérations (3 max, boucle 06↔05 + boucle 07/08↔06 plafonnée à 2 reboucles côté Orchestrateur).
- [ ] Plafond de tokens par exécution : **non implémenté dans ce prototype** (limite connue — `TEAM_MAX_TOKENS` existe dans `Team_Config` mais n'est pas encore lu/appliqué par les agents). À ajouter avant une mise en production à fort volume.
