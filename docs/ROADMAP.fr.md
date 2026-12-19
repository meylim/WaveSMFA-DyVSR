# Wave · Feuille de route scientifique

[Protocole détaillé en anglais](ROADMAP.md) · [Mesures actuelles](BENCHMARKS.md) · [Fiche du modèle](MODEL_CARD.md)

**Question de recherche** — Sur des œuvres inédites, Wave peut-il réduire le coût de calcul tout en respectant les couleurs, l’épaisseur des traits et les petits mouvements du visage ?

Les mesures actuelles de restauration portent sur deux extraits d’une seule œuvre. En ×4 dégradé, Wave prend 71,76 ms par image sur GPU contre 168,66 ms pour Anime 6B. Ce dernier obtient un meilleur LPIPS Alex. Sur les entrées propres, le bicubique obtient le meilleur PSNR. Le contrôle des couleurs porte séparément sur quatre plans. Ces résultats pilotes ne permettent pas de conclure à une supériorité générale.

| Étape | Livrable attendu et condition de passage |
| --- | --- |
| P0 · Référence | Conserver les poids v1 et vérifier [les empreintes](baseline.sha256) des graphes, de l’exemple et des résultats. L’inventaire est prêt. |
| P1 · Provenance | Pour chaque source, consigner auteur, transformations, licence, justificatif et décision de diffusion. Exclure les éléments incertains du lot public. |
| P2 · Reproduction | Faire reconstruire le projet dans un environnement vierge. Comparer PyTorch et ONNX en ×2 et ×4. Distinguer reproduction de l’inférence, des mesures et de l’entraînement. |
| P3 · Protocole | Geler les œuvres de test sans recoupement avec l’entraînement, les dégradations, les critères d’exclusion et les seuils avant les mesures. |
| P4 · Comparaisons | Tester bicubique, Anime 6B et une méthode vidéo compatible. Publier résultats par plan, incertitude par œuvre, cas défavorables, mémoire et latences médiane et p95. Séparer GPU et export complet sur CPU. |
| P5 · Étude indépendante | Comparer les clips en aveugle, ordre aléatoire et égalité possible. Fixer effectif, consentement et analyse à l’avance. Distinguer l’étude des avis reçus sur GitHub. |
| P6 · Publication | Préparer article, bibliographie, scripts et résultats bruts. Après revue indépendante et contrôle des droits, décider du préprint, de la fiche Hugging Face et du dépôt Zenodo avec DOI. |

**Premier test proposé.** Isoler une scène où seule la bouche bouge, une pause immobile et une coupe franche. Comparer Wave avec et sans mémoire temporelle. Contrôler chaque horodatage, mesurer le mouvement des lèvres et le scintillement du fond face au master, puis examiner les traces éventuelles après la coupe. Publier aussi les séquences où Wave échoue.

Les étapes P1 à P6 restent à valider. Aucun article n’a été soumis dans le cadre de cette feuille de route.
