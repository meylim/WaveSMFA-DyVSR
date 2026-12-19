# WaveSMFA-DyVSR · Agrandissement vidéo pour l’animation japonaise

[English](README.md) · [Vidéo MP4](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-input-x4.mp4) · [Mesures](docs/BENCHMARKS.md) · [Architecture et publications](docs/RESEARCH.md)

**Wave** agrandit les images et les vidéos d’animation en **×2 et ×4**. Le projet cherche à préserver les couleurs, la douceur des éclairages et l’épaisseur du trait avec un modèle assez léger pour une carte graphique grand public.

[![Sol Levante, entrée 540p à gauche et rendu Wave ×4 à droite](assets/wave-input-x4.webp)](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-input-x4.mp4)

**À gauche, l’entrée 540p** est agrandie au plus proche voisin pour rendre les pixels visibles. **À droite, Wave ×4** reconstruit la même zone en 4K. Observe les cheveux dans la lumière bleue, puis les mèches qui traversent l’œil.

[Vidéo à 24 images/s · 8 s](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-input-x4.mp4) · [Préparation de l’entrée 540p](docs/BENCHMARKS.md) · *Sol Levante* (2020), Netflix / Production I.G. [Extraits adaptés sous CC BY 4.0](docs/MEDIA.md). L’aperçu animé est à 12 images/s.

| Paramètres déployés | Poids | 540p → 4K | 1080p → 4K |
|---:|---:|---:|---:|
| **901 326** | **3,55 Mio** | **71,76 ms** · 13,94 im/s | **189,20 ms** · 5,29 im/s |

Temps de calcul par image sur RTX 3070 8 Go en TensorRT FP16. La vidéo retrouve sa cadence d’origine après traitement.

## Wave et Real-ESRGAN Anime 6B

[Comparatif vidéo à trois colonnes](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-sol-levante.mp4) · [Aperçu animé](assets/demo.webp)

Real-ESRGAN Anime 6B traite chaque image indépendamment. Wave réutilise des informations de l’image précédente et corrige un agrandissement bilinéaire. La différence se voit surtout là où un trait net rencontre une ombre douce.

Regarde les cheveux devant le visage et les reflets dans l’œil. Real-ESRGAN Anime 6B dessine des contours plus francs. Wave garde des transitions plus douces. Des mèches fines présentes dans le [master 4K](assets/sky-reference.png) disparaissent dans les deux versions.

[![Comparatif des contours et de la lumière en ×4](assets/sky.png)](assets/sky.png)

Avec les mêmes entrées dégradées, Wave traite une image de 540p vers 4K en **71,76 ms**, contre **168,66 ms** pour Anime 6B. Sur les quatre scènes de la démo, l’écart moyen ΔE76 par rapport au master atteint **3,58** pour Wave, **4,01** pour Anime 6B et **3,88** pour le bicubique. Cette mesure inclut la luminosité et les différences de contours. Les 32 images proviennent du même film.

## Limites actuelles et axes d’amélioration

- **Traits fins en ×4.** Sur le [gros plan original de l’œil](assets/iris-reference.png), certains cils et cheveux restent distincts alors qu’ils se confondent dans le rendu. Il faut tester davantage de petits visages, de mèches et de textes, tout en surveillant les dégradés autour des traits.
- **Diversité des données.** L’entraînement s’appuie sur 2 000 séquences de cinq images issues de 48 vidéos. Deux images consécutives se ressemblent souvent. Enrichir le corpus en styles, transferts anciens, grains et niveaux de compression aiderait à tester la généralisation. Les quatre scènes de la démo viennent du même film.
- **Temps d’entraînement court.** Les poids publiés correspondent à environ 2 h 18 d’entraînement enregistré. La validation a retenu le pas 6 000 sur les 16 000 de la seconde phase. Pour évaluer l’intérêt d’un entraînement plus long, il faudra comparer plusieurs durées sur un corpus élargi et contrôler les couleurs, les traits et le mouvement sur des scènes inédites. [Détail des durées](docs/RESEARCH.md#training-and-provenance).
- **Mouvements discrets.** La réutilisation d’images presque identiques peut figer une bouche. Le filtre vérifie les changements par zones d’environ 16×16 pixels. L’option `--dedup_thresh 0` force le traitement de chaque image. Les dialogues et les panoramiques rapides restent à surveiller.
- **Performances.** L’objectif est de rester sous un million de paramètres pour les deux échelles réunies et de réduire le temps de calcul sur une carte de 8 Go. En 540p → 4K, le modèle prend 71,76 ms par image. Pour tenir 24 images/s, toute la chaîne devrait tenir en 41,67 ms. La priorité est de mesurer le coût des blocs du réseau et des transferts vidéo avant d’alourdir le modèle.

## Performances et fidélité

![Temps GPU et nombre de paramètres](assets/performance.svg)

| Entrée dégradée → 4K | Calcul Wave | Calcul Anime 6B | PSNR Wave / 6B ↑ | LPIPS Alex Wave / 6B ↓ |
|---|---:|---:|---:|---:|
| 1080p ×2 | 189,20 ms | 894,07 ms | 31,11 / 28,05 | 0,1676 / 0,1790 |
| 540p ×4 | 71,76 ms | 168,66 ms | 27,66 / 26,38 | 0,3380 / 0,2705 |

Mesures sur RTX 3070 8 Go, TensorRT FP16, sans décodage ni encodage. En ×2, Anime 6B calcule une image ×4 par tuiles, ensuite réduite en 4K. Ce redimensionnement est exclu du chronométrage. En ×4 dégradé, Anime 6B obtient un meilleur LPIPS. Sur les entrées propres, le bicubique obtient les meilleurs PSNR et SSIM. [Protocole complet](docs/BENCHMARKS.md).

## Essayer sur une image

Les poids des deux échelles sont inclus dans le dépôt. Utilise Python 3.10 à 3.13 dans un environnement dédié.

```bash
git clone https://github.com/meylim/WaveSMFA-DyVSR.git
cd WaveSMFA-DyVSR
python -m pip install -r requirements.txt
python wave_image.py assets/sky-reference.png outputs/exemple.png --scale 2
```

Le script fonctionne sur CPU ou CUDA. Remplace le chemin du PNG par ton image. Pour tester la récurrence, lance `python -m unittest -v`.

## Traiter une vidéo

Dans un environnement avec PyTorch 2.6 CUDA, TensorRT 11.5 et NVENC HEVC, construis les moteurs sur ta carte graphique. [Installation détaillée et dimensions compatibles](docs/VIDEO.md).

```bash
python -m pip install -r requirements-trt.txt
python src/export_wavesmfa_trt.py
python src/upscale_video_trt.py --input episode.mkv --output outputs/episode_4k.mkv --engine cache/wave_x2_fp16.engine --scale 2
```

Pour une entrée 960×540, choisis `--scale 4 --engine cache/wave_x4_fp16.engine`. Pour traiter toutes les images, ajoute `--dedup_thresh 0`. La sortie vidéo est en SDR BT.709 8 bits.

## Fonctionnement

Une transformée de Haar sépare les basses fréquences et les détails. Une porte temporelle choisit les informations à conserver de l’image précédente. Douze blocs travaillent à demi-résolution sur chaque axe. La tête DySample ×2 ou ×4 prédit ensuite une correction ajoutée à un agrandissement bilinéaire. Le modèle déployé contient **901 326 paramètres**.

[Documentation scientifique](docs/RESEARCH.md) · [Fiche du modèle](docs/MODEL_CARD.md) · [Résultats CSV](docs/results.csv) · [Licence BSD-3-Clause du code et des poids](LICENSE)
