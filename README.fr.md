<h1 align="center"><img src="assets/wave-fr.jpg" width="100%" alt="WaveSMFA-DyVSR · Super-résolution vidéo pour l’animation japonaise"></h1>

<p align="center">⭐ Wave t’est utile ? <a href="https://github.com/meylim/WaveSMFA-DyVSR"><b>Ajoute une étoile au dépôt</b></a> pour le faire découvrir.</p>

<p align="center">
  <a href="https://meylim.github.io/WaveSMFA-DyVSR/download.html"><b>↓ Téléchargements</b></a>　·　
  <a href="https://meylim.github.io/WaveSMFA-DyVSR/"><b>▶ Tester Wave</b></a>　·　
  <a href="https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-full-frame.mp4"><b>Vidéo 4K</b></a>　·　
  <a href="https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave.pth">Poids · 3,55 Mio</a>　·　
  <a href="https://meylim.github.io/WaveSMFA-DyVSR/research.html">Étude Wave v1</a>　·　
  <a href="docs/BENCHMARKS.md">Mesures</a>　·　
  <a href="README.md">English</a>
　·　<a href="https://huggingface.co/Sajidla/WaveSMFA-DyVSR">Hugging Face</a>　·　<a href="https://meylim.github.io/WaveSMFA-DyVSR/integrations.html">Intégrations</a>
</p>

<p align="center"><a href="https://doi.org/10.5281/zenodo.25453803"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.25453803.svg" alt="DOI 10.5281/zenodo.25453803"></a></p>

**WaveSMFA-DyVSR** agrandit les vidéos d’animation en **×2 et ×4** avec un seul modèle récurrent de **901 326 paramètres**. Le but est de conserver la palette, la douceur des éclairages et l’épaisseur du trait avec un coût de calcul réduit.

<p align="center">
  <img src="assets/wave-rule.svg" width="100%" alt=""><br>
  <b>Wave v1 est une preuve de concept (PoC).</b> Environ <a href="docs/RESEARCH.md#training-and-provenance">2 h 18 d’entraînement</a> pour cette version.<br>
  Je travaille déjà sur une version améliorée.<br>
  <img src="assets/wave-rule.svg" width="100%" alt="">
</p>

<p align="center"><a href="https://github.com/meylim"><b>Suivez-moi sur GitHub pour découvrir la suite ↗</b></a></p>

[![Tester le lecteur Wave et comparer les six versions](assets/player-fr.jpg)](https://meylim.github.io/WaveSMFA-DyVSR/)

**[Essayer le lecteur ↗](https://meylim.github.io/WaveSMFA-DyVSR/)**　Choisis 540p ou 1080p, puis passe de l’entrée au bicubique ou à Wave sans perdre ta position. Mets en pause et utilise les flèches ← et → pour avancer image par image.

## <img src="docs/views/nox.png" width="48" alt="Nox" align="center"> Wave Desktop　/　Tes images, tes vidéos

https://github.com/user-attachments/assets/52c93414-e624-4336-8d9e-ad6289a10db3

**[Télécharger Wave Desktop](https://github.com/meylim/WaveSMFA-DyVSR/releases/tag/desktop-v1.3.0)**　·　[Mode d’emploi](desktop/README.md)　·　[Clip d’essai](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/desktop-v1.3.0/Sol-Levante.mp4)

**[Essayer Wave Studio 1.4 Alpha 3 et Android 0.4](https://github.com/meylim/WaveSMFA-DyVSR/releases/tag/desktop-v1.4.0-alpha.3)** · Installateurs Windows, Mac, Ubuntu et Android. Sur ordinateur, les exports peuvent reprendre après interruption. Signatures de test uniquement. Vérifie les empreintes avant installation.

[Windows x64](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/desktop-v1.3.0/Wave-Windows-x64.zip)　·　[Mac Apple Silicon](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/desktop-v1.3.0/Wave-macOS-AppleSilicon.zip)　·　[Mac Intel](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/desktop-v1.3.0/Wave-macOS-Intel.zip)　·　[Linux x64](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/desktop-v1.3.0/Wave-Linux-x64.tar.gz)

Dépose ta vidéo, marque le début et la fin de l’extrait, puis trace le cadre à garder avec **Crop**. Choisis **×2** ou **×4** et compare avant d’exporter. La lecture de contrôle est muette. L’export conserve les pistes audio compatibles. Tout se passe sur ton CPU, hors ligne.

*Capture de l’application avec [Sol Levante](docs/MEDIA.md). Sélection des fichiers et attentes raccourcies. Les exports HD peuvent être longs. Archives sans signature d’éditeur.*

## Wave Local　/　Python · ComfyUI · VapourSynth

[Installer Wave Local](https://meylim.github.io/WaveSMFA-DyVSR/integrations.html) · [Comfy Registry · 0.2.2](https://registry.comfy.org/nodes/wave-sr-local) · [Ancien kit 0.2.0](https://meylim.github.io/WaveSMFA-DyVSR/downloads/Wave-Local-0.2.0.zip) · [Guide technique](integrations/README.md) · [PyPI](https://pypi.org/project/wave-sr-local/)

```sh
python -m pip install "wave-sr-local[hub]" Pillow
```

Sur CPU, `Wave.from_pretrained(scale=2)` télécharge et vérifie le fichier ONNX depuis [Hugging Face](https://huggingface.co/Sajidla/WaveSMFA-DyVSR). Choisis 4 pour le ×4. Les deux exports utilisent un état entre les images. Le kit inclut les workflows ComfyUI et un exemple VapourSynth. Les poids sont disponibles séparément.

## Projection　/　Quatre scènes en mouvement

https://github.com/user-attachments/assets/4c81cbaf-3dc7-4af9-87ac-0d4846ff7b0b

![Ordre de lecture · 540p / Wave ×4 / Wave ×2](docs/views/sequence-fr.svg)

Les quatre plans passent chacun trois fois. Le bicubique et Wave ×4 utilisent la même entrée 540p compressée. Wave ×2 part d’un 1080p propre. Le lecteur affiche un aperçu en 720p. **[Voir en 4K · 24 s](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-full-frame.mp4)**

*Sol Levante* (2020) · Netflix / Production I.G · [CC BY 4.0 · extraits adaptés](docs/MEDIA.md)

<details>
<summary><b>Télécharger les trois vidéos 4K sans légende</b></summary>

| Vidéos sans légende · 3840 × 2160 | Lecture | Rendu complet |
|:---|:---:|---:|
| Bicubique · 540p → 4K | 8 s · 24 fps | [MP4 · 73 Mo](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/bicubic-540p.mp4) |
| **Wave ×4** · 540p → 4K | 8 s · 24 fps | [MP4 · 75 Mo](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-540p-x4.mp4) |
| **Wave ×2** · 1080p → 4K | 8 s · 24 fps | [MP4 · 106 Mo](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-1080p-x2.mp4) |

</details>

## Voir la différence

**Lance la vidéo, mets-la en pause, puis déplace la barre de lecture.** La séparation suit la position de lecture. Au début, tu vois le bicubique. À la fin, Wave occupe toute l’image. Observe les mèches devant l’œil.

### Du 540p à la 4K　/　Wave ×4

https://github.com/user-attachments/assets/60c3d2f7-bcd2-4312-9fd0-7001fcb67963

### Du 1080p à la 4K　/　Wave ×2

https://github.com/user-attachments/assets/9b3d5fd9-afb4-459c-902a-3dd2878c44ba

## Plein cadre　/　Avant et après

Clique sur chaque aperçu pour ouvrir le fichier sans perte. Les deux exemples utilisent des scènes différentes pour montrer les détails du visage et du décor.

### 01　/　La lumière dans les cheveux　·　Wave ×4

Observe les mèches devant l’œil et la transition entre le ciel et les cheveux.

**Entrée　/　540p**　·　Source compressée

<a href="docs/views/sky-source-540p.webp"><img src="docs/views/sky-source-540p.webp" width="100%" alt="Sol Levante · 540p"></a>

**Wave ×4　/　3840 × 2160**　·　[Ouvrir en pleine résolution](docs/views/sky-wave-540p-x4.webp)

<a href="docs/views/sky-wave-540p-x4.webp"><img src="docs/views/wide-sky-wave-540p-x4.webp" width="100%" alt="Wave ×4 · 4K"></a>

**[Déplacer le curseur ↗](https://meylim.github.io/WaveSMFA-DyVSR/?scene=sky&a=source-540p&b=wave-540p-x4#stills)**　·　[Master 4K](docs/views/sky-master.webp)　·　[Détail vidéo](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-input-x4.mp4)

### 02　/　Les textures de la forêt　·　Wave ×2

Suis les contours du bois sculpté, puis regarde le feuillage derrière les branches.

**Entrée　/　1080p**　·　Source propre

<a href="docs/views/forest-source-1080p.webp"><img src="docs/views/wide-forest-source-1080p.webp" width="100%" alt="Sol Levante · 1080p"></a>

**Wave ×2　/　3840 × 2160**　·　[Ouvrir en pleine résolution](docs/views/forest-wave-1080p-x2.webp)

<a href="docs/views/forest-wave-1080p-x2.webp"><img src="docs/views/wide-forest-wave-1080p-x2.webp" width="100%" alt="Wave ×2 · 4K"></a>

**[Déplacer le curseur ↗](https://meylim.github.io/WaveSMFA-DyVSR/?scene=forest&a=source-1080p&b=wave-1080p-x2#stills)**　·　[Master 4K](docs/views/forest-master.webp)　·　[Détail vidéo](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-detail-x2.mp4)　·　[Côte à côte](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-input-x2.mp4)

[![Télécharger les poids](assets/weights-fr.svg)](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave.pth)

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

[Comparatif vidéo à trois colonnes](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-sol-levante.mp4) · [Aperçu animé](assets/demo.webp)

Real-ESRGAN Anime 6B traite chaque image indépendamment. Wave réutilise des informations de l’image précédente et corrige un agrandissement bilinéaire. La différence se voit surtout là où un trait net rencontre une ombre douce.

Observe les mèches de cheveux devant la lueur bleue. Anime 6B accentue les contours du visage. Wave conserve une transition plus douce entre la frange et la joue. Dans les deux rendus, certaines mèches visibles sur le [cadrage original en 4K](assets/light-reference.png) disparaissent.

[![Comparatif des contours et de la lumière en ×4](assets/light.png)](assets/light.png)

Dans les zones sombres de l’écorce, observe les fines hachures à l’intérieur des nœuds. Anime 6B lisse davantage ces zones et renforce les contours. Wave conserve plus de variations à l’intérieur des formes. [Voir le cadrage original en 4K](assets/forest-reference.png).

[![Texture du bois en ×4](assets/forest.png)](assets/forest.png)

[![Cheveux et dégradés sur le ciel](assets/sky.png)](assets/sky.png)

[Cadrage original du ciel](assets/sky-reference.png)

[![Reflets et mèches devant l’œil](assets/iris.png)](assets/iris.png)

[Cadrage original de l’œil](assets/iris-reference.png)

Sur les quatre scènes de la démo, l’écart moyen ΔE76 par rapport au master atteint **3,58** pour Wave, **4,01** pour Anime 6B et **3,88** pour le bicubique. Cette mesure inclut la luminosité et les différences de contours. Les 32 images proviennent du même film. [Protocole et graphique](docs/BENCHMARKS.md#color-check-on-the-demo).

## Limites de Wave v1

- **Traits fins en ×4.** Sur le [gros plan original de l’œil](assets/iris-reference.png), certains cils et cheveux restent distincts alors qu’ils se confondent dans le rendu. Il faut tester davantage de petits visages, de mèches et de textes, tout en surveillant les dégradés autour des traits.
- **Diversité des données.** L’entraînement s’appuie sur 2 000 séquences de cinq images issues de 48 vidéos. Deux images consécutives se ressemblent souvent. Enrichir le corpus en styles, transferts anciens, grains et niveaux de compression aiderait à tester la généralisation. Les quatre scènes de la démo viennent du même film.
- **Temps d’entraînement court.** L’expérience complète a totalisé environ 5 h 04 d’entraînement, essais ultérieurs compris. La validation a retenu le pas 6 000 sur les 16 000 de la seconde phase. Les données d’entraînement restent privées. [Détail des durées](docs/RESEARCH.md#training-and-provenance).
- **Mouvements discrets.** La réutilisation d’images presque identiques peut figer une bouche. Le filtre vérifie les changements par zones d’environ 16×16 pixels. L’option `--dedup_thresh 0` force le traitement de chaque image. Les dialogues et les panoramiques rapides restent à surveiller.
- **Performances.** L’objectif est de rester sous un million de paramètres pour les deux échelles réunies et de réduire le temps de calcul sur une carte de 8 Go. En 540p → 4K, le modèle prend 71,76 ms par image. Pour tenir 24 images/s, toute la chaîne devrait tenir en 41,67 ms.

## Fidélité en 1080p sur quatre films

**La qualité de la source change le résultat.** Sur *Morevna* en ×2, Wave gagne 1,40 dB de PSNR sur le bicubique après flou et compression JPEG. Sur les mêmes scènes sans dégradation ajoutée, le bicubique gagne 1,76 dB.

[![Écart de PSNR entre Wave et le bicubique selon le film et la dégradation](assets/psnr-1080p.svg)](docs/REPORT.md)

Sur les onze extraits de *Morevna*, *Big Buck Bunny*, *Sintel* et *Sol Levante*, Wave obtient le plus faible écart de couleur moyen ΔE00 pour chaque film aux deux échelles sur les entrées dégradées. Sur les entrées propres, le bicubique l’emporte en ΔE00 et FSRCNN en LPIPS Alex. Ces extraits courts ne permettent pas de conclure à une préférence visuelle.

[Rapport technique et graphiques](docs/REPORT.md) · [Moyennes par film](docs/results-1080p.csv) · [Scores par extrait](docs/clips-1080p.csv)

## Pilote 4K sur Sol Levante

![Temps GPU et nombre de paramètres](assets/performance.svg)

| Entrée dégradée → 4K | Calcul Wave | Calcul Anime 6B | PSNR Wave / 6B ↑ | LPIPS Alex Wave / 6B ↓ |
|---|---:|---:|---:|---:|
| 1080p ×2 | 189,20 ms | 894,07 ms | 31,11 / 28,05 | 0,1676 / 0,1790 |
| 540p ×4 | 71,76 ms | 168,66 ms | 27,66 / 26,38 | 0,3380 / 0,2705 |

Mesures sur RTX 3070 8 Go, TensorRT FP16, sans décodage ni encodage. En ×2, Anime 6B calcule une image ×4 par tuiles, ensuite réduite en 4K. Ce redimensionnement est exclu du chronométrage. En ×4 dégradé, Anime 6B obtient un meilleur LPIPS. Sur les entrées propres, le bicubique obtient les meilleurs PSNR et SSIM. [Protocole complet](docs/BENCHMARKS.md).

**Répétition sur les mêmes pixels.** Les 60 valeurs de qualité concordent à l’arrondi près. En ×4 dégradé, la seconde mesure donne 71,84 ms pour Wave et 170,84 ms pour Anime 6B. [Résultats de la répétition](docs/REPORT.md#separate-4k-repeat).

[![Architecture et recherche](assets/paper-fr.jpg)](docs/RESEARCH.md)

## Citer l’étude Wave v1

Sur quatre films, deux passes ×2 gagnent 0,216 dB de PSNR sur le ×4 direct après réduction en RVB, mais perdent en moyenne 0,125 dB sur six profils H.264, HEVC et AV1. Ces écarts ne mesurent pas la préférence des spectateurs.

Latreche, S. (2026). [*Compression and repeated upscaling in animation: a paired evaluation of Wave v1, bicubic interpolation and Real-ESRGAN Anime 6B*](https://doi.org/10.5281/zenodo.25453803). Zenodo. Rapport technique v1.0 · sans évaluation par les pairs.

[DOI 10.5281/zenodo.25453803](https://doi.org/10.5281/zenodo.25453803) · [BibTeX](docs/wave.bib) · [CITATION.cff](CITATION.cff)

## Fonctionnement

Une transformée de Haar sépare les basses fréquences et les détails. Une porte temporelle choisit les informations à conserver de l’image précédente. Douze blocs travaillent à demi-résolution sur chaque axe. La tête DySample ×2 ou ×4 prédit ensuite une correction ajoutée à un agrandissement bilinéaire. Le modèle déployé contient **901 326 paramètres**.

[Documentation scientifique](docs/RESEARCH.md) · [Fiche du modèle](docs/MODEL_CARD.md) · [Résultats CSV](docs/results.csv) · [Licence BSD-3-Clause du code et des poids](LICENSE)

[Nox et l’identité visuelle de Wave](docs/BRAND.md)

[Aide et FAQ](https://meylim.github.io/WaveSMFA-DyVSR/download.html#faq) · [Historique](CHANGELOG.md) · [Discussions](https://github.com/meylim/WaveSMFA-DyVSR/discussions) · [Signaler un problème](https://github.com/meylim/WaveSMFA-DyVSR/issues/new/choose)

## Suivre mes projets

[Abonne-toi à mon profil GitHub](https://github.com/meylim) pour suivre les progrès de Wave et découvrir mes autres projets dès leur publication.
