# Team_GestionErreurs_10 — Note (pas un prompt IA)

Ce workflow n'utilise pas d'agent IA. Il est déclenché automatiquement par n8n (`Error Trigger`) chaque fois qu'un workflow `Team_*` dont il est configuré comme **workflow d'erreur** (Settings → Error Workflow) échoue sur un nœud non géré.

Actions :
1. Journalise l'erreur dans l'onglet `Erreurs` (run_id si disponible, workflow, nœud, message, timestamp).
2. Envoie une alerte Telegram au canal d'approbation pour notification immédiate.

Aucune donnée n'est perdue : l'exécution en échec reste consultable dans l'historique n8n (`Executions`), et une trace est ajoutée au `Erreurs` même quand le run_id d'origine n'est pas récupérable.
