# Wave · Feuille de route scientifique

[Protocole détaillé en anglais](ROADMAP.md) · [Mesures actuelles](BENCHMARKS.md) · [Fiche du modèle](MODEL_CARD.md)

**Question de recherche** — Sur des œuvres inédites, Wave peut-il réduire le coût de calcul tout en respectant les couleurs, l’épaisseur des traits et les petits mouvements du visage ?

Le [rapport technique de Wave v1](REPORT.md) couvre onze extraits de quatre films en 1080p et une répétition du pilote 4K. Les mesures de temps GPU ne couvrent pas les exports sur processeur.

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

**Bilan de la v1.** Les mesures locales et les tableaux par extrait sont disponibles. La vérification complète de la provenance, la réplication indépendante et les tests en aveugle restent ouverts. Aucun article soumis.
