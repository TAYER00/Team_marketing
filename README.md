
Oui — le workflow est complet de bout en bout (brief client → recherche → stratégie → copywriting → image/hook → critique/raffinage → approbation humaine → publication), et oui, il manque l'intégration réelle Instagram (carrousel natif via Graph API) — seul un post Facebook texte simple existe actuellement, pas de token/credential Instagram configuré


# Team_AI — Équipe d'agents IA marketing (n8n)

Prototype fonctionnel d'une équipe d'agents IA orchestrée par n8n, pour produire du contenu marketing (posts, emails, scripts, fiches) et qualifier des leads, pour des PME/indépendants francophones. Pipeline complet : cadrage → recherche → stratégie → copywriting → storytelling → critique/correction (boucle) → approbation humaine (Telegram) → validation/publication (dry-run par défaut) → analyse des angles gagnants. Erreurs journalisées et alertées globalement.

## Style de contenu : UGC

Depuis la dernière mise à jour, 02/03/04 sont orientés **UGC (User Generated Content)** : accroches "POV:"/confession, storytelling à la première personne, ton familier, visuels "filmés au téléphone" (pas de rendu publicitaire léché), et une **suggestion de motion design** textuelle par contenu (transitions, mouvement de caméra, rythme de montage) — exploitable par un monteur humain. Pas de génération vidéo réelle pour l'instant (nécessiterait une nouvelle credential, ex. Veo/Runway — à discuter si besoin).

## Carrousel (3 contenus par post)

`Team_Orchestrateur_00` génère maintenant **3 contenus distincts** par demande (une slide par angle stratégique parmi ceux proposés par 02), pour un post carrousel Instagram : chaque slide passe par tout le pipeline qualité (03→04→06↔05) indépendamment. L'approbation (07) montre la photo de la 1ère slide et les 3 textes réunis pour une décision unique ; la validation (08) journalise les 3 slides séparément dans `Contenus`. **Limite connue** : la boucle "Modifier → re-raffinage automatique" a été retirée pour le carrousel (ambiguë sur laquelle des 3 slides corriger) — une réponse "Modifier" journalise la demande sans relance automatique.

## Architecture

| #  | Workflow                    | Rôle                                                                                                                                                                                    | ID n8n               |
| -- | --------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------- |
| 00 | `Team_Orchestrateur_00`   | Reçoit la demande (formulaire), orchestre tout le pipeline                                                                                                                              | `GTcBMGgeT91cGoOx` |
| 01 | `Team_RechercheClient_01` | Extrait douleurs/mots exacts/objections/preuves depuis des verbatims                                                                                                                     | `XqPT51wI3pEdmuT9` |
| 02 | `Team_Strategie_02`       | Positionnement, avatar, angles, ton de marque                                                                                                                                            | `pcwlpbEMSQysH0sZ` |
| 03 | `Team_Copywriter_03`      | Accroche, corps, CTA, variantes + **hashtags, mots-clés SEO, types de communautés où diffuser**                                                                                         | `2JNR2YgQnLTKs9Dj` |
| 04 | `Team_Narrateur_04`       | Structure storytelling (situation/douleur/déclic/résultat), intègre les hashtags à la fin de `texte_final` + **génère et héberge le visuel associé** (`image_url`)                  | `AC7stOS9R6Dz7G8I` |
| 05 | `Team_Critique_05`        | Note sur grille (clarté/preuve/accroche/CTA/cohérence) → décision                                                                                                                    | `XTdFVw00xo4Pzrwn` |
| 06 | `Team_Raffineur_06`       | Boucle avec 05 (max 3 tentatives), corrige ou escalade à l'humain                                                                                                                       | `TcQ1SFnMdhGep0Cu` |
| 07 | `Team_Approbation_07`     | Envoie la photo (si disponible) puis le texte sur Telegram (Approuver/Rejeter/Modifier), attend la réponse                                                                            | `WjVfHF62cM9RY8Wd` |
| 08 | `Team_Validation_08`      | Applique la décision humaine ; publication gatée par `DRY_RUN`                                                                                                                       | `bUDmwYs1bYF28ChQ` |
| 09 | `Team_Analyste_09`        | Planifié quotidien : agrège le score des angles dans `Angles_Gagnants`                                                                                                               | `mjA7A61WGzx1JP6V` |
| 10 | `Team_GestionErreurs_10`  | Error Trigger global : journalise + alerte Telegram                                                                                                                                      | `AifgwE4TyxF1TIxs` |
| — | `Team_Setup_BDD_util`     | **Utilitaire ponctuel** (hors pipeline, voir `CHECKLIST_CONFORMITE.md`) : a créé le Google Sheet. JSON conservé pour reproductibilité, supprimé de l'instance après usage. | —                   |

Chaque workflow 01-09 a **deux déclencheurs** : `Declencheur Production` (`Execute Workflow Trigger`, utilisé par l'Orchestrateur) et `Declencheur Test` (webhook, utilisé par la suite de tests — voir `/tests`).

### Credentials réutilisées (aucune créée par moi)

- `Google Gemini(PaLM) Api account` — modèle IA de tous les agents (via nœuds `AI Agent` + `Chat Model Gemini` + `Structured Output Parser`, LangChain) **et génération d'image** (`gemini-3.1-flash-image-preview`, dans 04).
- `Google Sheets account` — base de données partagée (`Team_AI_Database`).
- `Telegram account` — canal d'approbation (07, texte + photo) et d'alerte (10).
- `Facebook Graph account` — publication réelle (08, hors DRY_RUN).
- `Cloudinary account` — héberge les images générées par 04 (upload, URL publique `secure_url` utilisée tout au long du pipeline).

### Base de données

- **Google Sheet `Team_AI_Database`** (id `1jUyGTvdJmWqAupUO7_fPAoFGj_q49VibkGBw7LW7fv8`), onglets : `Runs`, `Recherche`, `Strategie`, `Contenus` (colonne `image_url` ajoutée), `Angles_Gagnants` (journal append-only), `Erreurs`.
- **Data Table n8n `Team_Config`** (id `lEFhH7UjOl9wNFmF`) — config système sans credential : `TEAM_DRY_RUN`, `TEAM_SEUIL_SCORE` (8), `TEAM_MAX_ITERATIONS` (3), `TEAM_MAX_TOKENS` (8000), `TEAM_SPREADSHEET_ID`, `TEAM_TELEGRAM_CHAT_ID`.

### Génération d'image (ajoutée à 04)

`Team_Narrateur_04` produit désormais un champ `direction_visuelle` (description de l'image) et `texte_image_overlay` (texte court incrusté sur l'image, style caption UGC) en plus du texte, génère l'image via Gemini (`gemini-3.1-flash-image-preview`), puis :
1. **L'enregistre localement** sur disque (`C:\Users\USER\Downloads\sageX3_Api\TEAM_AI\contenue\`, nommé `<client>_<run_id>.png`) — ce chemin doit faire partie de la variable d'environnement `N8N_RESTRICT_FILE_ACCESS_TO` de cette instance n8n (voir note tunnel ci-dessous, même contrainte).
2. **L'héberge sur Cloudinary** (dossier `team-ai-contenus`) pour obtenir une URL publique (`image_url`).

`image_url` est ensuite propagée à travers tout le reste du pipeline (05 → 06 → 07 → 08) jusqu'au journal `Contenus`. Le workflow 07 envoie la photo sur Telegram avant de demander l'approbation, pour que l'humain voie le visuel avant de valider. La copie locale sert de sauvegarde/archive ; toute publication réelle (Instagram/Facebook) continue d'utiliser `image_url` (URL publique requise par leurs API).

**Mode test (pas d'appel Cloudinary)** : `Team_Narrateur_04` détecte automatiquement s'il est appelé en test (`Declencheur Test` direct, ou `is_test` propagé depuis l'Orchestrateur quand lui-même est testé via son `Declencheur Test`) et **saute l'upload Cloudinary** dans ce cas (`image_url` renvoyée vide). La génération d'image Gemini et la sauvegarde locale restent actives. En production réelle (formulaire), Cloudinary est toujours appelé normalement.

**Texte incrusté sur l'image** : contrairement à la version précédente (qui interdisait tout texte sur l'image), le prompt de génération demande désormais d'incruster `texte_image_overlay` (3-8 mots max, fourni par le Narrateur) en caption bold blanche style UGC Instagram/TikTok. ⚠️ Les modèles de génération d'image reproduisent parfois mal du texte (fautes, lettres déformées) — c'est volontairement court pour limiter le risque, et l'approbation humaine (07, qui affiche la photo) reste le filet de sécurité avant publication.

### Ciblage / visibilité sociale (ajouté à 03 → propagé à 04)

`Team_Copywriter_03` produit désormais, en plus d'accroche/corps/cta/variantes :
- `hashtags` (8-15, adaptés au `canal`) — repris tels quels par `Team_Narrateur_04` à la toute fin de `texte_final`, donc publiés automatiquement avec le post (08).
- `mots_cles_seo` (3-6) — mots-clés de recherche pour alimenter plus tard une description/alt-text ; journalisés dans `Contenus` mais pas encore utilisés ailleurs dans le pipeline.
- `suggestions_diffusion` (2-4) — **types** de communautés où partager manuellement (ex. "groupes Facebook de PME locales"), pas de nom de page/groupe réel et jamais de `@mention` dans le post : taguer des comptes non consentants expose à un signalement spam/ban par Meta/Instagram. Diffusion dans ces communautés = action humaine manuelle, hors n8n.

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
4. `Team_Config.TEAM_TELEGRAM_CHAT_ID` est déjà renseigné (`5865342248`) — voir note tunnel ci-dessous si tu changes de machine/instance.
5. Activer tous les workflows 00-10 (requis pour que `Execute Workflow` fonctionne entre eux).

## Important — variables d'environnement n8n (à refixer à chaque redémarrage)

Cette instance n8n dépend de deux variables d'environnement qui ne sont PAS garanties de survivre à un redémarrage du processus (héritage d'environnement Windows peu fiable d'une session à l'autre) :

- **`N8N_WEBHOOK_URL`** — sans URL publique, Telegram ne peut pas livrer les messages (approbation 07, alertes 10). Cette instance tournait en local (`localhost:5678`) sans URL publique — **c'était la cause du blocage initial**, pas le bot ni le credential.
- **`N8N_RESTRICT_FILE_ACCESS_TO`** — doit inclure `C:\Users\USER\Downloads\ecom;C:\Users\USER\Downloads\sageX3_Api\TEAM_AI` (séparés par `;`) pour que l'écriture locale d'image (04) fonctionne ET que l'autre système (`ecom`) continue de fonctionner. Sans ça, n8n refuse l'écriture avec « Access to the file is not allowed », même dans un sous-dossier autorisé. Cette variable est aussi persistée au niveau utilisateur Windows (`setx`-équivalent), mais **le process n8n ne la relit qu'à son démarrage** — toujours la fixer explicitement dans la commande de lancement.

Correctif appliqué pour cette session :
1. Tunnel `ngrok http 5678` lancé → URL publique temporaire `https://guzzler-rift-diner.ngrok-free.dev`.
2. n8n relancé en fixant explicitement les deux variables dans la même commande de lancement (ne pas compter sur l'héritage) :
   ```powershell
   $env:N8N_WEBHOOK_URL = "https://guzzler-rift-diner.ngrok-free.dev/"
   $env:N8N_RESTRICT_FILE_ACCESS_TO = "C:\Users\USER\Downloads\ecom;C:\Users\USER\Downloads\sageX3_Api\TEAM_AI"
   & "C:\Program Files\nodejs\node.exe" "C:\Users\USER\AppData\Roaming\npm\node_modules\n8n\bin\n8n" start
   ```
3. Workflows 07/10 réactivés pour réenregistrer leurs webhooks Telegram avec la nouvelle URL.

**⚠️ Cette URL ngrok gratuite est temporaire** : si tu redémarres ngrok ou ta machine, l'URL change et il faudra remettre à jour `N8N_WEBHOOK_URL` (et revérifier `N8N_RESTRICT_FILE_ACCESS_TO`) puis réactiver 07 et 10. Pour une utilisation durable, prévoir soit un compte ngrok payant (URL fixe), soit héberger n8n sur un serveur avec une vraie adresse publique — et dans tous les cas, lancer n8n avec ces variables fixées explicitement plutôt que de compter sur l'environnement ambiant.

## Lancer les tests

```bash
cd tests
python run_tests.py            # tous les tests
python run_tests.py --only 05  # un seul workflow
```

Ces tests appellent les webhooks `Declencheur Test` de chaque workflow avec les fixtures de `/tests/fixtures/`. Ils utilisent de vrais appels Gemini et écrivent réellement dans `Team_AI_Database` (c'est voulu — seules les **publications externes** sont bloquées par DRY_RUN, pas l'écriture en base). Le test du workflow 07 nécessite une réponse humaine réelle sur Telegram (il met le test en pause jusqu'à ce que tu répondes dans l'app).

## Passer de DRY_RUN à la production

1. ✅ 07 vérifié réel (chat_id configuré, test manuel d'approbation Telegram effectué avec succès).
2. Dans `Team_Config`, mettre `TEAM_DRY_RUN` à `false`.
3. Adapter le nœud `Publier Facebook` de `Team_Validation_08` à la vraie page/compte du client (ce prototype publie un simple post texte sur `me/feed` — une publication Instagram avec image nécessite le flux conteneur-média déjà utilisé dans vos autres workflows `Publication Instagram - Auto`).

## Limites connues de ce prototype

- Le commentaire humain lors d'un "Modifier" (07/08) n'est pas encore injecté comme instruction prioritaire dans `Team_Raffineur_06` (qui ne voit que les retours du Critique) — amélioration future.
- `Team_Analyste_09` utilise le score du Critique comme proxy de performance, pas de vraies métriques d'engagement externes (à brancher plus tard, ex. Meta Insights).
- La publication réelle (08, hors DRY_RUN) ne couvre que le cas texte simple (Facebook `me/feed`) ; `image_url` est disponible dans 08 mais pas encore branchée sur le flux conteneur-média Instagram (déjà utilisé dans vos autres workflows `Publication Instagram - Auto`) — amélioration future directe.
- Écritures Google Sheets en rafale (tests lancés très vite l'un après l'autre) peuvent déclencher un 429 "too many requests" transitoire côté API Google — pas un bug logique, juste une limite de débit à connaître en usage intensif.
- Si une slide passe par la boucle de correction (05 ↔ 06), le Correcteur (06) ne connaît pas explicitement le bloc hashtags en fin de texte et pourrait le reformuler/perdre en réécrivant — à vérifier lors des tests réels sur une slide corrigée ; amélioration future si besoin (détacher les hashtags du texte avant critique, les rattacher après correction).
