"""Rebuild the four performance figures with Python 3 and Matplotlib."""
from math import log2
from pathlib import Path
from statistics import median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results/v0.1.4"
OUT = ROOT / "charts"
RX, CM, PY, PHP = "rxmd", "cmark-0.31.2", "Python-Markdown", "league-commonmark"
LABELS = {
    RX: "rxmd 0.1.4", CM: "cmark 0.31.2", "MD4C": "MD4C 0.6.0",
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
INDEPENDENT = {
    "real_awesome_readme": "Awesome README",
    "real_node_readme": "Node.js README",
    "real_pandas_readme": "pandas README",
    "real_rust_readme": "Rust README",
    "real_react_changelog": "React changelog",
    "real_commonmark_spec": "CommonMark spec",
    "syn_code_unicode_256k": "Code and Unicode",
    "syn_crlf_tabs": "CRLF and tabs",
    "syn_deep_quote_list": "Nested quotes and lists",
    "syn_empty": "Empty input",
    "syn_images_links_256k": "Images and links",
    "syn_inline_heavy_256k": "Dense inline markup",
    "syn_nested_256k": "Nested blocks",
    "syn_no_trailing_newline": "No final newline",
    "syn_plaintext_1m": "Plain text",
    "syn_plaintext_16m": "Plain text",
    **{f"syn_techdoc_{s}": "Technical document" for s in ("4k", "64k", "1m", "8m")},
    "path_backticks": "Backtick runs",
    "path_emph_mixed": "Mixed emphasis (*a_)",
    "path_emph_openers": "Unclosed emphasis",
    "path_entities": "Entities",
    "path_html_comment_open": "Open HTML comments",
    "path_link_openers": "Open links",
    "path_nested_brackets": "Nested brackets",
    "path_open_brackets": "Open brackets",
    "path_quotes_deep": "5,000 nested quotes",
    "path_refdefs": "Reference definitions",
}


def medians():
    inputs, sizes, data = {}, {}, {}
    for line in (RESULTS / "inputs.txt").read_text().splitlines():
        kind, kib, count, digest = line.split()
        key = kind if kind in INDEPENDENT else kind + kib
        assert key not in sizes and int(kib) == (int(count) + 1023) // 1024
        inputs[kind, kib] = key
        sizes[key] = int(count)
    assert set(sizes) == INPUTS.keys() | INDEPENDENT.keys()
    for line in (RESULTS / "results.txt").read_text().splitlines():
        kind, kib, engine, status, rss, *times = line.split()
        key = inputs[kind, kib], engine
        assert key not in data
        if status == "depth-limit":
            assert key == ("path_quotes_deep", RX) and not times
            data[key] = None, status
            continue
        assert len(times) == 21
        us = [round(float(t) * 1_000_000) for t in times]
        assert min(us) > 0
        data[key] = median(us) / 1000, status
    expected = {(k, e) for k in INPUTS for e in NATIVE + SCRIPTS}
    expected.update((k, e) for k in INDEPENDENT for e in NATIVE)
    assert set(data) == expected
    return data, sizes


def speed(data, sizes, labels, name, title):
    ratios = {}
    for key in labels:
        rx, status = data[key, RX]
        cm, reference = data[key, CM]
        assert reference == "exact" and status in ("exact", "depth-limit")
        ratios[key] = cm / rx if rx is not None else None
    keys = list(labels)
    if labels is INDEPENDENT:
        keys.sort(key=lambda k: ratios[k] or 0, reverse=True)
    height = .48 * len(keys) + 2
    fig, ax = plt.subplots(figsize=(15, height))
    fig.subplots_adjust(left=.025, right=.975, bottom=.25 / height, top=1 - 1.1 / height)
    ax.set_xlim(0, 1)
    ax.set_ylim(-.6, len(keys) + .3)
    ax.axis("off")
    fig.text(.025, 1 - .45 / height, title, fontsize=23, weight="bold", color=INK)
    fig.text(.025, 1 - .83 / height,
             "Median milliseconds including startup   /   21 fresh processes per CLI   /   "
             "Ratios compare byte-identical HTML on a log scale", color=GRAY)
    for x, label in [(0, "Input"), (.312, "Bytes"), (.445, LABELS[RX]),
                     (.59, LABELS[CM]), (.99, "cmark time ÷ rxmd time")]:
        ax.text(x, len(keys) - .25, label, weight="bold", color=INK,
                ha="left" if x == 0 else "right")
    # Center bars at parity so reciprocal ratios have equal lengths.
    center = .76
    scale = .14 / max(abs(log2(r)) for r in [2, *ratios.values()] if r is not None)
    ax.plot([0, 1], [len(keys) - .5] * 2, color="#C8D4DC")
    for i, key in enumerate(keys):
        y = len(keys) - i - 1
        if i % 2 == 0:
            ax.axhspan(y - .48, y + .48, color="#F2F6F8", zorder=0)
        ax.text(0, y, labels[key].split(" · ")[0], va="center")
        ax.text(.312, y, f"{sizes[key]:,}", ha="right", va="center")
        for x, engine in [(.445, RX), (.59, CM)]:
            value, status = data[key, engine]
            text = f"{value:.3f}" if value is not None else "depth limit"
            ax.text(x, y, text, color=GREEN if engine == RX and value is not None else INK,
                    va="center", ha="right", weight="bold" if engine == RX else "normal")
        ratio = ratios[key]
        if ratio is None:
            ax.text(.99, y, "—", ha="right", va="center")
            continue
        color = GREEN if ratio > 1 else ORANGE if ratio < 1 else GRAY
        ax.barh(y, log2(ratio) * scale, left=center, height=.46, color=color)
        ax.text(.99, y, f"{ratio:.3f}×", color=color, ha="right", va="center")
    ax.vlines(center, -.48, len(keys) - .52, color=INK, lw=1, ls="--")
    fig.savefig(OUT / (name + ".png"), dpi=150)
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
    samples, sizes = medians()
    OUT.mkdir(exist_ok=True)
    speed(samples, sizes, INPUTS, "cmark", "Markdown to HTML")
    speed(samples, sizes, INDEPENDENT, "independent", "Markdown to HTML on 30 independent inputs")
    comparison(samples, "native", ["guide1024", "text10240", "nested1024", "images1024"], NATIVE)
    comparison(samples, "cli", ["guide128", "guide1024"], [RX] + SCRIPTS)
