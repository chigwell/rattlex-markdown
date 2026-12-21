"""Rebuild the three performance figures with Python 3 and Matplotlib."""
from pathlib import Path
from statistics import median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results/v0.1.3/results.txt"
OUT = ROOT / "charts"
RX, CM, PY, PHP = "rxmd", "cmark-0.31.2", "Python-Markdown", "league-commonmark"
LABELS = {
    RX: "rxmd 0.1.3", CM: "cmark 0.31.2", "MD4C": "MD4C 0.6.0",
    PHP: "PHP CommonMark", PY: "Python-Markdown*",
}
NATIVE = [RX, CM, "cmark-gfm", "MD4C", "pulldown-cmark"]
SCRIPTS = [PY, "markdown-it", PHP]
INK, GREEN, ORANGE, GRAY = "#152D41", "#007B6A", "#BC4F20", "#516A80"
INPUTS = {
    "guide128": "Guide · 128 KiB", "guide1024": "Guide · 1 MiB",
    "readme1024": "README · 1 MiB", "text1024": "Text · 1 MiB",
    "text4096": "Text · 4 MiB", "text10240": "Text · 10 MiB",
    "manual182": "Manual · 182 KiB", "varied1024": "Varied · 1 MiB",
    "nested1024": "Nested · 1 MiB", "images1024": "Images · 1 MiB",
}


def medians():
    data = {}
    for line in RESULTS.read_text().splitlines():
        kind, size, engine, status, rss, *times = line.split()
        key = kind + size, engine
        assert len(times) == 21 and key not in data
        us = [round(float(t) * 1_000_000) for t in times]
        assert min(us) > 0
        data[key] = median(us) / 1000, status
    assert set(data) == {(k, e) for k in INPUTS for e in NATIVE + SCRIPTS}
    return data


def speed(data):
    fig, ax = plt.subplots(figsize=(13.6, 7.3))
    fig.subplots_adjust(left=.035, right=.975, bottom=.04, top=.83)
    ax.set_xlim(0, 1)
    ax.set_ylim(-.7, 10.25)
    ax.axis("off")
    fig.text(.035, .93, "Markdown to HTML", fontsize=23, weight="bold", color=INK)
    fig.text(.035, .875, "Median milliseconds per conversion   /   21 fresh processes   /   Byte-identical HTML",
             color=GRAY, fontsize=14)
    for x, label in [(0, "Input"), (.325, LABELS[RX]), (.484, LABELS[CM]),
                     (.55, "cmark time ÷ rxmd time")]:
        ax.text(x, 9.73, label, fontsize=14, weight="bold", color=INK,
                ha="left" if x in (0, .55) else "right")
    ratios = [data[k, CM][0] / data[k, RX][0] for k in INPUTS]
    scale = .365 / max(1, *ratios)
    ax.plot([0, 1], [9.48, 9.48], color="#C8D4DC")
    for i, ((key, title), ratio) in enumerate(zip(INPUTS.items(), ratios)):
        y = 9 - i
        if i % 2 == 0:
            ax.axhspan(y - .48, y + .48, color="#F2F6F8", zorder=0)
        ax.text(0, y, title, va="center")
        for x, engine in [(.325, RX), (.484, CM)]:
            value, status = data[key, engine]
            assert status == "exact"
            ax.text(x, y, f"{value:.3f}", color=GREEN if engine == RX else INK,
                    va="center", ha="right", weight="bold" if engine == RX else "normal")
        ax.barh(y, ratio * scale, left=.55, height=.46, color=GREEN if ratio > 1 else ORANGE)
        ax.text(.55 + max(1, ratio) * scale + .01, y, f"{ratio:.2f}×", va="center", fontsize=13)
    ax.vlines(.55 + scale, -.48, 9.45, color=INK, lw=1, ls="--")
    fig.savefig(OUT / "cmark.png", dpi=150)
    plt.close(fig)


def comparison(data, name, keys, engines):
    fig, axes = plt.subplots(len(keys) // 2, 2, figsize=(15, 3.9 * (len(keys) // 2)),
                             layout="constrained")
    fig.get_layout_engine().set(w_pad=.25, h_pad=.28, wspace=.035, hspace=.03)
    for ax, key in zip(axes.flat, keys):
        rows = []
        for engine in engines:
            value, status = data[key, engine]
            assert status == ("missing-LF" if engine == PY else "exact")
            rows.append((value, engine))
        rows.sort()
        colors = {RX: GREEN, CM: ORANGE}
        bars = ax.barh(range(len(rows)), [v for v, e in rows], height=.59,
                       color=[colors.get(e, GRAY) for v, e in rows])
        ax.set_yticks(range(len(rows)), [LABELS.get(e, e) for v, e in rows])
        ax.invert_yaxis()
        ax.set_title(INPUTS[key], weight="bold", pad=14)
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#E1E8EE")
        ax.set_xlim(0, rows[-1][0] * 1.28)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=5))
        ax.bar_label(bars, labels=[f"{v:.2f}" for v, e in rows], padding=5, fontsize=12)
        ax.set_xlabel("Median time (ms), including startup", labelpad=8)
    if PY in engines:
        fig.supxlabel("* Python-Markdown omitted the final newline.", fontsize=13, color=GRAY)
    fig.savefig(OUT / (name + ".png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    plt.rcParams.update({"font.size": 14, "text.color": INK, "axes.labelcolor": INK,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.spines.left": False, "axes.spines.bottom": False,
                         "xtick.major.size": 0, "ytick.major.size": 0, "ytick.major.pad": 8,
                         "xtick.color": GRAY, "ytick.color": INK, "axes.titlecolor": INK})
    samples = medians()
    OUT.mkdir(exist_ok=True)
    speed(samples)
    comparison(samples, "native", ["guide1024", "text10240", "nested1024", "images1024"], NATIVE)
    comparison(samples, "cli", ["guide128", "guide1024"], [RX] + SCRIPTS)
