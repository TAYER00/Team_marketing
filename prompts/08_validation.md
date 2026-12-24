# Team_Validation_08 — Note (pas un prompt IA)

Ce workflow n'utilise pas d'agent IA. Il applique la décision humaine reçue de `Team_Approbation_07` :
- `rejeter` → le contenu est archivé (statut `rejete` dans l'onglet `Contenus`), rien n'est publié.
- `modifier` → le contenu repart en correction (`Team_Raffineur_06`) avec le commentaire humain comme nouvelle instruction ; c'est l'Orchestrateur qui gère ce retour en boucle.
- `approuver` → publication, **gatée par `TEAM_DRY_RUN`** (table `Team_Config`) :
  - `DRY_RUN=true` (défaut) : aucune action externe réelle, uniquement une écriture dans le journal (`Contenus` avec statut `publie_dry_run`).
  - `DRY_RUN=false` : publication réelle via Facebook Graph API (post texte sur la page). À adapter par client (page cible, visuel) avant mise en production réelle — ce prototype couvre le cas texte simple.
