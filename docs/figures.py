"""Rebuild Wave v1 tables and SVGs from the two public clip score files."""
import csv
from itertools import product
from pathlib import Path
from statistics import mean

DOCS = Path(__file__).resolve().parent
ASSETS = DOCS.parent / "assets"
FILMS = {"Morevna": [90, 240, 420], "Big Buck Bunny": [90, 240, 420],
         "Sintel": [90, 240, 420], "Sol Levante": [64.9, 144.9]}
METHODS = ["Wave", "Anime 6B", "FSRCNN", "Bicubic"]
COLORS = ["#ffbe59", "#92b3ff", "#78dbce", "#ebd9ce"]
KINDS = ["degraded", "clean"]
SCALES = [2, 4]


def aggregate(source, output, films, methods):
    with (DOCS / source).open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        metrics = reader.fieldnames[5:]
        clips = list(reader)
    data = {}
    for r in clips:
        key = (r["film"], r["input"], int(r["scale"]), r["method"], float(r["start_s"]))
        if key in data:
            raise ValueError(f"Duplicate observation {key}")
        data[key] = r
    results = {}
    with (DOCS / output).open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["film", "input", "scale", "method", *metrics])
        for key in product(films, KINDS, SCALES, methods):
            group = [data.pop((*key, t)) for t in films[key[0]]]
            scores = {k: mean(float(r[k]) for r in group) for k in metrics
                      if not (key[-1] == "Bicubic" and k == "active_ms")}
            results[key] = scores
            writer.writerow([*key, *(f"{scores[k]:.9f}" if k in scores else "" for k in metrics)])
    if data:
        raise ValueError("Unexpected observations")
    return results


def figure(results, metric, filename, heading, subtitle):
    # A shared zero-based axis for each panel. Bar length encodes absolute error.
    ceiling = {"delta_e00": 4.0, "lpips_alex": 0.6}[metric]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="812" '
           'viewBox="0 0 1200 812" font-family="Arial, sans-serif">',
           f'<title>{heading} · 1080p</title>',
           '<rect width="1200" height="812" rx="14" fill="#141f39"/>']

    def label(x, y, value, size=21, color="#fff0d9", weight=400):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'font-weight="{weight}">{value}</text>')

    label(38, 53, heading, 34, weight=700)
    label(38, 91, subtitle, 22, "#bac9ed")
    for j, name in enumerate(METHODS):
        label(38 + j * 215, 136, "●  " + name, 23, COLORS[j], 700)
    for col, scale in enumerate(SCALES):
        left = 234 + col * 476
        label(left, 190, f"{1080 // scale}p → 1080p   /   {scale}×", 23, weight=700)
        for i, film in enumerate(FILMS):
            y = 216 + 138 * i
            if not col:
                label(38, y + 32, film, 22, weight=700)
                label(38, y + 62, f"{len(FILMS[film])} clips", 19, "#bac9ed")
            for j, method in enumerate(METHODS):
                v = results[film, "degraded", scale, method][metric]
                if not 0 <= v <= ceiling:
                    raise ValueError("Adjust axis range")
                length = 343 * v / ceiling
                top = y + 29 * j
                svg.append(f'<rect x="{left}" y="{top}" width="{length:.2f}" height="15" '
                           f'rx="4" fill="{COLORS[j]}"/>')
                label(round(left + length + 10), top + 15, f"{v:.4f}", 19, COLORS[j])
    label(38, 784, "Lower is closer to the reference   /   Same scale in both columns   /   Mean by film", 20, "#bac9ed")
    (ASSETS / filename).write_bytes(("\n".join(svg) + "\n</svg>\n").encode())


def contrast(results):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="524" '
           'viewBox="0 0 1200 524" font-family="Arial, sans-serif" fill="#fff0d9">',
           '<title>Wave minus bicubic PSNR for 1080p output</title>',
           '<rect width="1200" height="524" rx="14" fill="#141f39"/>',
           '<text x="38" y="52" font-size="32" font-weight="700">Wave − bicubic   /   PSNR difference in dB</text>',
           '<text x="38" y="94" font-size="22" fill="#ffbe59">● Degraded input</text>',
           '<text x="270" y="94" font-size="22" fill="#92b3ff">● Clean input</text>']
    for i, film in enumerate(FILMS):
        y = 201 + 77 * i
        svg.append(f'<text x="38" y="{y+12}" font-size="22">{film}</text>')
        for col, scale in enumerate(SCALES):
            x = 485 + 460 * col
            if not i:
                svg.append(f'<text x="{x}" y="149" font-size="23" text-anchor="middle">{1080//scale}p → 1080p</text>')
                svg.append(f'<path d="M{x} 170v310" stroke="#8594af"/>')
            for j, kind in enumerate(KINDS):
                group = film, kind, scale
                d = results[(*group, "Wave")]["psnr_db"] - results[(*group, "Bicubic")]["psnr_db"]
                width = abs(d) * 70
                if width > 165:
                    raise ValueError(f"Check axis {d}")
                left = x if d > 0 else x - width
                top = y - 16 + 28 * j
                tx = x + width + 8 if d > 0 else x - width - 8
                anchor = "start" if d > 0 else "end"
                color = COLORS[j]
                svg.append(f'<rect x="{left:.2f}" y="{top}" width="{width:.2f}" height="16" fill="{color}"/>')
                svg.append(f'<text x="{tx:.2f}" y="{top+15}" fill="{color}" font-size="19" text-anchor="{anchor}">{d:+.2f}</text>')
    svg.append('<text x="38" y="501" fill="#bac9ed" font-size="20">← Higher PSNR for bicubic     /     Zero at each vertical line     /     Higher PSNR for Wave →</text>')
    (ASSETS / "psnr-1080p.svg").write_bytes(("\n".join(svg) + "\n</svg>\n").encode())


if __name__ == "__main__":
    scores = aggregate("clips-1080p.csv", "results-1080p.csv", FILMS, METHODS)
    contrast(scores)
    aggregate("repeat-4k.csv", "results-4k-repeat.csv", {"Sol Levante": FILMS["Sol Levante"]},
              ["Wave", "Anime 6B", "Bicubic"])
    figure(scores, "delta_e00", "color-1080p.svg", "Color difference   /   ΔE00",
           "Degraded inputs   ·   SDR, assumed sRGB   ·   Sampled CIEDE2000")
    figure(scores, "lpips_alex", "lpips-1080p.svg", "Perceptual distance   /   LPIPS Alex",
           "Degraded inputs   ·   Tiled evaluation   ·   A proxy for perception, without human ratings")
