# Team_Orchestrateur_00 — Note (pas un prompt IA)

Ce workflow n'utilise pas d'agent IA directement : il orchestre les autres via `Execute Workflow`.

## Rôle
1. Reçoit une demande (formulaire) : client, type de contenu, canal, brief, avis clients (optionnel).
2. Génère un `run_id` unique et l'attache à chaque appel de sous-workflow (traçabilité de bout en bout).
3. Appelle `Team_RechercheClient_01` puis `Team_Strategie_02` **une fois** (recherche et positionnement communs à tout le post).
4. **Boucle sur 3 slides** (carrousel) : pour chaque slide, prend un angle différent parmi ceux proposés par 02, puis appelle `Team_Copywriter_03` → `Team_Narrateur_04` (texte + visuel UGC + suggestion motion design) → `Team_Raffineur_06` (qui gère lui-même la boucle avec `Team_Critique_05`). Les 3 résultats sont accumulés dans un tableau `contenus_carrousel`.
5. Envoie **une seule demande d'approbation** (`Team_Approbation_07`) montrant la photo de la slide 1 et les 3 textes réunis.
6. **Boucle sur 3 slides** à nouveau pour la publication : appelle `Team_Validation_08` pour chaque slide avec la même décision humaine, journalisant chacune séparément dans `Contenus`.
7. Retourne le résultat final (décision, run_id, nb_slides=3).

## Limites connues (prototype)
- La boucle "Modifier → re-raffinage automatique" qui existait pour un contenu unique a été **retirée** pour le carrousel : avec 3 slides, il serait ambigu de savoir laquelle corriger automatiquement. Une réponse "Modifier" journalise la demande (statut `modification_demandee`) mais ne relance pas seule le Raffineur — à traiter manuellement (nouvelle demande) pour l'instant.
- Le commentaire humain lors d'un "Modifier" n'est pas injecté dans le prompt du Raffineur (déjà noté avant le carrousel, toujours vrai).
- `suggestion_motion_design` (ajouté dans 04) n'est pas encore propagé jusqu'à 07/08/Sheets — disponible dans la sortie de `Team_Narrateur_04` uniquement pour l'instant.
