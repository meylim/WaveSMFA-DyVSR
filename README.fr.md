<h1 align="center"><img src="docs/views/wave.svg" width="100%" alt="WaveSMFA-DyVSR · Super-résolution vidéo pour l’animation japonaise"></h1>

<p align="center">
  <a href="https://meylim.github.io/WaveSMFA-DyVSR/"><b>◐ Comparer les images</b></a>　·　
  <a href="https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-full-frame.mp4"><b>▶ Vidéo 4K</b></a>　·　
  <a href="https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave.pth">Poids · 3.55 MiB</a>　·　
  <a href="docs/BENCHMARKS.md">Mesures</a>　·　
  <a href="README.md">English</a>
</p>

**WaveSMFA-DyVSR** agrandit les vidéos d’animation en **×2 et ×4** avec un seul modèle récurrent de **901 326 paramètres**. Le but est de conserver la palette, la douceur des éclairages et l’épaisseur du trait avec un coût de calcul réduit.

https://github.com/user-attachments/assets/4c81cbaf-3dc7-4af9-87ac-0d4846ff7b0b

![Ordre de lecture · 540p / Wave ×4 / Wave ×2](docs/views/sequence-fr.svg)

Les quatre plans passent chacun trois fois. Le bicubique et Wave ×4 utilisent la même entrée 540p compressée. Wave ×2 part d’un 1080p propre. Le lecteur affiche un aperçu en 720p. **[Voir en 4K · 24 s](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-full-frame.mp4)**

*Sol Levante* (2020) · Netflix / Production I.G · [CC BY 4.0 · extraits adaptés](docs/MEDIA.md)

## Voir la différence

**Lance la vidéo, mets-la en pause, puis déplace la barre de lecture.** La séparation suit la position de lecture. Au début, tu vois le bicubique. À la fin, Wave occupe toute l’image. Observe les mèches devant l’œil.

### 540p → 4K　/　Wave ×4

https://github.com/user-attachments/assets/60c3d2f7-bcd2-4312-9fd0-7001fcb67963

<details>
<summary><b>Voir le même balayage en 1080p → 4K　/　Wave ×2</b></summary>

https://github.com/user-attachments/assets/9b3d5fd9-afb4-459c-902a-3dd2878c44ba

</details>

Les deux lecteurs montrent un détail compressé. Pour déplacer la séparation directement sur une image sans perte, utilise le **[comparateur plein cadre ↗](https://meylim.github.io/WaveSMFA-DyVSR/)**.

<details>
<summary><b>Télécharger les trois vidéos 4K sans légende</b></summary>

| Vidéos sans légende · 3840 × 2160 | Lecture | Rendu complet |
|:---|:---:|---:|
| Bicubique · 540p → 4K | 8 s · 24 fps | [MP4 · 73 MB](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/bicubic-540p.mp4) |
| **Wave ×4** · 540p → 4K | 8 s · 24 fps | [MP4 · 75 MB](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-540p-x4.mp4) |
| **Wave ×2** · 1080p → 4K | 8 s · 24 fps | [MP4 · 106 MB](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-1080p-x2.mp4) |

</details>

<details>
<summary><b>Déplier　·　540p → 4K　/　Wave ×4</b></summary>

| Entrée · 540p | Wave ×4 · 4K |
|:---:|:---:|
| [![540p](docs/views/mini-sky-source-540p.webp)](docs/views/sky-source-540p.webp) | [![Wave ×4](docs/views/mini-sky-wave-540p-x4.webp)](docs/views/sky-wave-540p-x4.webp) |

Clique sur une image pour ouvrir sa version sans perte.

[Curseur](https://meylim.github.io/WaveSMFA-DyVSR/?a=source-540p&b=wave-540p-x4) · [Référence 4K](docs/views/sky-master.webp) · [Détail vidéo](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-input-x4.mp4)

</details>

<details>
<summary><b>Déplier　·　1080p → 4K　/　Wave ×2</b></summary>

| Entrée · 1080p | Wave ×2 · 4K |
|:---:|:---:|
| [![1080p](docs/views/mini-sky-source-1080p.webp)](docs/views/sky-source-1080p.webp) | [![Wave ×2](docs/views/mini-sky-wave-1080p-x2.webp)](docs/views/sky-wave-1080p-x2.webp) |

Clique sur une image pour ouvrir sa version sans perte.

[Curseur](https://meylim.github.io/WaveSMFA-DyVSR/?a=source-1080p&b=wave-1080p-x2) · [Référence 4K](docs/views/sky-master.webp) · [Détail vidéo](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-detail-x2.mp4) · [Vidéo côte à côte](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-input-x2.mp4)

</details>

<details>
<summary><b>Comparer la texture des arbres　·　Bicubique, Wave et master</b></summary>

[540p → 4K · Bicubique et Wave ×4](https://meylim.github.io/WaveSMFA-DyVSR/?scene=forest) · [1080p → 4K · Wave ×2](https://meylim.github.io/WaveSMFA-DyVSR/?scene=forest&a=source-1080p&b=wave-1080p-x2) · [Wave ×2 / Master](https://meylim.github.io/WaveSMFA-DyVSR/?scene=forest&a=wave-1080p-x2&b=master)

</details>

## Essayer sur une image

Les poids des deux échelles sont inclus dans le dépôt. Utilise Python 3.10 à 3.13 dans un environnement dédié.

```bash
git clone https://github.com/meylim/WaveSMFA-DyVSR.git
cd WaveSMFA-DyVSR
python -m pip install -r requirements.txt
python wave_image.py docs/views/sky-source-540p.webp outputs/exemple.png --scale 4
```

Le script fonctionne sur CPU ou CUDA. Remplace le chemin du WebP par ton image. Pour tester la récurrence, lance `python -m unittest -v`.

## Traiter une vidéo

Dans un environnement avec PyTorch 2.6 CUDA, TensorRT 11.5 et NVENC HEVC, construis les moteurs sur ta carte graphique. [Installation détaillée et dimensions compatibles](docs/VIDEO.md).

```bash
python -m pip install -r requirements-trt.txt
python src/export_wavesmfa_trt.py
python src/upscale_video_trt.py --input episode.mkv --output outputs/episode_4k.mkv --engine cache/wave_x2_fp16.engine --scale 2
```

Pour une entrée 960×540, choisis `--scale 4 --engine cache/wave_x4_fp16.engine`. Pour traiter toutes les images, ajoute `--dedup_thresh 0`. La sortie vidéo est en SDR BT.709 8 bits.

## Wave et Real-ESRGAN Anime 6B

Wave conserve des transitions plus douces. Anime 6B renforce les contours et obtient un meilleur LPIPS sur les entrées 540p dégradées. Sur ces mêmes entrées, Wave met **71,76 ms** par image contre **168,66 ms** pour Anime 6B.

<details>
<summary><b>Voir les différences de trait, de texture et de couleur</b></summary>

[Comparatif vidéo à trois colonnes](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-sol-levante.mp4) · [Aperçu animé](assets/demo.webp)

Real-ESRGAN Anime 6B traite chaque image indépendamment. Wave réutilise des informations de l’image précédente et corrige un agrandissement bilinéaire. La différence se voit surtout là où un trait net rencontre une ombre douce.

Regarde les cheveux devant le visage et les reflets dans l’œil. Real-ESRGAN Anime 6B dessine des contours plus francs. Wave garde des transitions plus douces. Des mèches fines présentes dans le [master 4K](assets/sky-reference.png) disparaissent dans les deux versions.

[![Comparatif des contours et de la lumière en ×4](assets/sky.png)](assets/sky.png)

Sur les quatre scènes de la démo, l’écart moyen ΔE76 par rapport au master atteint **3,58** pour Wave, **4,01** pour Anime 6B et **3,88** pour le bicubique. Cette mesure inclut la luminosité et les différences de contours. Les 32 images proviennent du même film.

</details>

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

## Fonctionnement

Une transformée de Haar sépare les basses fréquences et les détails. Une porte temporelle choisit les informations à conserver de l’image précédente. Douze blocs travaillent à demi-résolution sur chaque axe. La tête DySample ×2 ou ×4 prédit ensuite une correction ajoutée à un agrandissement bilinéaire. Le modèle déployé contient **901 326 paramètres**.

[Documentation scientifique](docs/RESEARCH.md) · [Fiche du modèle](docs/MODEL_CARD.md) · [Résultats CSV](docs/results.csv) · [Licence BSD-3-Clause du code et des poids](LICENSE)
