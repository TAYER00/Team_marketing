# Team_Analyste_09 — Note (pas un prompt IA)

Ce workflow n'utilise pas d'agent IA. Il tourne sur une planification (quotidienne) et :
1. Lit l'onglet `Contenus` (statut `publie` ou `valide`).
2. Lit l'onglet `Strategie` pour retrouver les angles associés à chaque `run_id`.
3. Calcule, par angle, le nombre d'utilisations et le score moyen des contenus qui l'utilisent.
4. Ajoute une ligne-snapshot par angle dans l'onglet `Angles_Gagnants` (journal historique, append-only — les lignes les plus récentes représentent l'état le plus à jour).

**Limite connue (prototype)** : ce projet ne branche pas encore de vraies métriques d'engagement externes (likes, clics, conversions) — le score utilisé comme proxy de performance est le score du Critique (`Team_Critique_05`), pas une mesure d'impact réel. À améliorer en branchant une source de métriques (ex. Meta Insights) quand disponible.
