"""Rebuild the three performance figures with Python 3 and Matplotlib."""
from pathlib import Path
from statistics import median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results/v0.1.2/results.txt"
OUT = ROOT / "charts"
RX, OLD, CM = "rxmd", "rxmd-0.1.1", "cmark-0.31.2"
LABELS = {
    RX: "rxmd 0.1.2", OLD: "rxmd 0.1.1", CM: "cmark 0.31.2",
    "league-commonmark": "PHP CommonMark", "MD4C": "MD4C 0.6.0",
}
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
        assert len(times) == 21
        data[kind + size, engine] = (median(map(float, times)) * 1000, status)
    return data


def speed(data):
    fig, ax = plt.subplots(figsize=(14, 7.6))
    fig.subplots_adjust(left=.21, right=.98, bottom=.04, top=.82)
    ax.set_xlim(0, 1)
    ax.set_ylim(-.5, 10.15)
    ax.axis("off")
    fig.text(.04, .93, "Markdown to HTML", fontsize=23, weight="bold", color=INK)
    fig.text(.04, .878, "Median milliseconds per conversion   /   21 fresh processes per input",
             color=GRAY, fontsize=14)
    for x, name in [(-.22, "Input"), (.13, "rxmd 0.1.1"), (.31, "rxmd 0.1.2"),
                    (.51, "cmark 0.31.2"), (.59, "cmark time ÷ rxmd 0.1.2 time")]:
        ax.text(x, 9.72, name, fontsize=13, weight="bold", color=INK,
                ha="left" if x in (-.22, .59) else "right")
    scale = .31 / max(1, *(data[k, CM][0] / data[k, RX][0] for k in INPUTS))
    for i, (key, title) in enumerate(INPUTS.items()):
        y = 9 - i - (.33 if i >= 6 else 0)
        if i == 6:
            ax.plot([-.22, 1], [y + .67] * 2, color="#C4D0D9", lw=1.2, clip_on=False)
        ax.text(-.22, y, title, color=INK, va="center")
        for x, engine in zip((.13, .31, .51), (OLD, RX, CM)):
            value, status = data[key, engine]
            assert status == "exact"
            ax.text(x, y, f"{value:.2f}", color=GREEN if engine == RX else INK,
                    va="center", ha="right", weight="bold" if engine == RX else "normal")
        ratio = data[key, CM][0] / data[key, RX][0]
        left = .59
        ax.barh(y, ratio * scale, left=left, height=.48, color=GREEN if ratio > 1 else ORANGE)
        ax.text(left + max(1, ratio) * scale + .012, y, f"{ratio:.2f}×", va="center", color=INK, fontsize=13)
    ax.axvline(.59 + scale, color=INK, lw=1, ls="--", ymax=.93)
    fig.savefig(OUT / "cmark.png", dpi=150, bbox_inches="tight", pad_inches=.3)
    plt.close(fig)


def comparison(data, name, keys, engines):
    fig, axes = plt.subplots(len(keys) // 2, 2, figsize=(15, 3.9 * (len(keys) // 2)),
                             layout="constrained")
    fig.get_layout_engine().set(w_pad=.25, h_pad=.28, wspace=.035, hspace=.03)
    for ax, key in zip(axes.flat, keys):
        rows = []
        for engine in engines:
            value, status = data[key, engine]
            if status == "exact" or (engine == "Python-Markdown" and status == "missing-LF"):
                rows.append((value, engine))
        rows.sort()
        colors = {RX: GREEN, CM: ORANGE, OLD: "#98ABBB"}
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
        ax.set_xlabel("Median time (ms)", labelpad=8)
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
    comparison(samples, "native", ["guide1024", "text4096", "nested1024", "images1024"],
               [RX, OLD, CM, "cmark-gfm", "MD4C", "pulldown-cmark"])
    comparison(samples, "cli", ["guide128", "text1024"],
               [RX, CM, "Python-Markdown", "markdown-it", "league-commonmark"])
