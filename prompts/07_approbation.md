# Team_Approbation_07 — Note (pas un prompt IA)

Ce workflow n'utilise pas d'agent IA : c'est une étape humaine. Il envoie le brouillon final (texte, score, type de contenu, canal) sur **Telegram** avec 3 options :
- **Approuver** → passe en validation/publication (`Team_Validation_08`).
- **Rejeter** → archivé, rien n'est publié.
- **Modifier** → la personne ajoute un commentaire libre ; le contenu repart en correction (`Team_Raffineur_06`) avec ce commentaire comme nouvelle instruction.

Aucune publication réelle n'a lieu dans ce workflow — il ne fait que recueillir la décision humaine, conformément à la contrainte n°4 (toute action irréversible exige une approbation explicite).
