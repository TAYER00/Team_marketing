# Team_Orchestrateur_00 — Note (pas un prompt IA)

Ce workflow n'utilise pas d'agent IA directement : il orchestre les autres via `Execute Workflow`.

## Rôle
1. Reçoit une demande (formulaire) : client, type de contenu, canal, brief, avis clients (optionnel).
2. Génère un `run_id` unique et l'attache à chaque appel de sous-workflow (traçabilité de bout en bout).
3. Appelle dans l'ordre : `Team_RechercheClient_01` → `Team_Strategie_02` → `Team_Copywriter_03` → `Team_Narrateur_04` → `Team_Raffineur_06` (qui gère lui-même la boucle avec `Team_Critique_05`) → `Team_Approbation_07` → `Team_Validation_08`.
4. Si l'humain demande une **modification** en 07/08, renvoie le contenu dans `Team_Raffineur_06` puis relance l'approbation — boucle plafonnée à 2 passages supplémentaires pour respecter la limite d'itérations.
5. Assemble et retourne le résultat final (texte publié/rejeté/archivé, décision, score).

## Limite connue (prototype)
Quand l'humain choisit « Modifier » avec un commentaire libre, ce commentaire n'est pas encore injecté directement dans le prompt du Raffineur (qui ne voit que les retours du Critique). Amélioration future : transmettre le commentaire humain comme instruction prioritaire à `Team_Raffineur_06`.
