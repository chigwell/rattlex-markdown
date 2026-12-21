#!/usr/bin/env python3
"""Recreate and verify the 30 Markdown files from the independent evaluation."""

import argparse
import hashlib
from pathlib import Path
import random
import subprocess
from tempfile import TemporaryDirectory


# Each pinned revision reproduces the corresponding original input.
SOURCES = {
    "real_awesome_readme.md": "https://raw.githubusercontent.com/sindresorhus/awesome/bc98e517ddca672f55f9857d714fc3ea3c3540b2/readme.md",
    "real_commonmark_spec.md": "https://raw.githubusercontent.com/commonmark/commonmark-spec/9103e341a973013013bb1a80e13567007c5cef6f/spec.txt",
    "real_node_readme.md": "https://raw.githubusercontent.com/nodejs/node/6be178e8d960bfc556d6737b005f1ce6ed0448ee/README.md",
    "real_pandas_readme.md": "https://raw.githubusercontent.com/pandas-dev/pandas/e90795ff0e9a648ffd1eb23385cea9749b0ea19d/README.md",
    "real_react_changelog.md": "https://raw.githubusercontent.com/facebook/react/e8738f0c628b4c321c5ce8077390ba48a8208341/CHANGELOG.md",
    "real_rust_readme.md": "https://raw.githubusercontent.com/rust-lang/rust/f0f849d96ff7c1ea57eca1de63a966e8f832baf5/README.md",
}
SYL = [
    "ka",
    "to",
    "mi",
    "ren",
    "sol",
    "va",
    "dru",
    "pe",
    "lin",
    "ous",
    "ter",
    "ag",
    "ib",
    "no",
    "qua",
    "zel",
    "fy",
    "mor",
    "eth",
    "ul",
    "ci",
    "ba",
    "shi",
    "wen",
    "ox",
    "ly",
    "gra",
    "tu",
    "jo",
    "hep",
]
UNI = [
    "Привет",
    "мир",
    "日本語",
    "テスト",
    "中文",
    "العربية",
    "ελληνικά",
    "naïve",
    "café",
    "Zürich",
    "🚀",
    "👩‍💻",
    "ß",
    "ﬁ",
    "İstanbul",
    "한국어",
    "עברית",
    "ñandú",
    "Ω",
    "—",
]


def generate(folder):
    # Keep the original order of random draws across files. The manifest
    # detects any drift in this generator or the Python random module.
    rnd = random.Random(20261221)

    def save(name, text):
        (folder / name).write_bytes(text.encode("utf-8"))

    def word(u=0.0):
        if rnd.random() < u:
            return rnd.choice(UNI)
        return "".join(rnd.choice(SYL) for _ in range(rnd.randint(1, 4)))

    def words(n, u=0.0):
        return " ".join(word(u) for _ in range(n))

    def inline(u=0.05):
        r = rnd.random()
        w = words(rnd.randint(1, 4), u)
        if r < 0.50:
            return w
        if r < 0.58:
            return f"*{w}*"
        if r < 0.66:
            return f"**{w}**"
        if r < 0.70:
            return f"***{w}***"
        if r < 0.74:
            return f"_{w} **{word()}** {word()}_"
        if r < 0.82:
            return f"`{w}`"
        if r < 0.90:
            return f'[{w}](https://{word()}.example/{word()}?q={rnd.randint(0, 9999)}&x=1 "{word()}")'
        if r < 0.93:
            return f"![{w} *{word()}*](/img/{word()}.png)"
        if r < 0.95:
            return f"<https://{word()}.example/{word()}>"
        if r < 0.97:
            return rnd.choice(
                ["&amp;", "&copy;", "&#x1F600;", "&nbsp;", "&notanentity;", "\\*", "\\[", "a < b > c & d"]
            )
        return f'<span class="{word()}">{w}</span>'

    def para(n=None, u=0.05, width=12):
        n = n or rnd.randint(8, 40)
        parts = [inline(u) for _ in range(n)]
        return "\n".join(" ".join(parts[i : i + width]) for i in range(0, n, width))

    def code_block():
        lang = rnd.choice(["python", "rust", "c", "", "sh", "json"])
        body = "\n".join(
            "    " * rnd.randint(0, 3)
            + f"{word()}({word()}, {rnd.randint(0, 99)});  // <{word()}> & *not em*"
            for _ in range(rnd.randint(2, 15))
        )
        fence = rnd.choice(["```", "~~~", "````"])
        return f"{fence}{lang}\n{body}\n{fence}"

    def indent_block(text, indent):
        return "\n".join(indent + line if line else "" for line in text.split("\n"))

    def lst(depth=0, maxd=4):
        ordered = rnd.random() < 0.4
        out_lines = []
        start = rnd.randint(1, 20)
        count = rnd.randint(2, 5)
        bullet = None if ordered else rnd.choice("-*+")
        for i in range(count):
            marker = f"{start + i}." if ordered else bullet
            ind = " " * len(marker) + " "
            item = para(rnd.randint(2, 8)).replace("\n", "\n" + ind)
            block = f"{marker} {item}"
            if depth < maxd and rnd.random() < 0.5:
                block += "\n\n" + indent_block(lst(depth + 1, maxd), ind)
            if rnd.random() < 0.15:
                block += "\n\n" + indent_block(code_block(), ind)
            out_lines.append(block)
        sep = "\n\n" if rnd.random() < 0.4 else "\n"
        return sep.join(out_lines)

    def quote(depth=0, maxd=3):
        inner = rnd.choice([para, lst, code_block])()
        if depth < maxd and rnd.random() < 0.5:
            inner += "\n\n" + quote(depth + 1, maxd)
        return "\n".join(("> " + line) if line else ">" for line in inner.split("\n"))

    def heading():
        if rnd.random() < 0.15:
            return f"{words(rnd.randint(1, 5))}\n{rnd.choice(['===', '---'])}"
        return "#" * rnd.randint(1, 6) + " " + para(rnd.randint(1, 4))

    def html_block():
        return f'<div class="{word()}">\n<p>{words(5)}</p>\n</div>'

    def refs(n):
        return "\n".join(f"[ref{i}]: https://{word()}.example/{i} '{word()}'" for i in range(n))

    def doc(target, mix, u=0.05):
        chunks, size = [], 0
        kinds, weights = zip(*mix.items())
        blocks = {
            "para": lambda: para(u=u),
            "list": lst,
            "quote": quote,
            "code": code_block,
            "heading": heading,
            "html": html_block,
            "hr": lambda: rnd.choice(["---", "***", "___"]),
            "reference": lambda: (
                f"See [{words(2)}][ref{rnd.randint(0, 49)}] and "
                f"[ref{rnd.randint(0, 49)}] and [nope][missing{len(chunks)}]."
            ),
        }
        while size < target:
            kind = rnd.choices(kinds, weights)[0]
            chunk = blocks[kind]()
            chunks.append(chunk)
            size += len(chunk.encode()) + 2
        return "\n\n".join(chunks) + "\n\n" + refs(50) + "\n"

    tech = {
        "para": 5,
        "list": 2,
        "quote": 1,
        "code": 2,
        "heading": 2,
        "html": 0.3,
        "hr": 0.3,
        "reference": 0.5,
    }
    for label, size in [("4k", 4_000), ("64k", 64_000), ("1m", 1_000_000), ("8m", 8_000_000)]:
        save(f"syn_techdoc_{label}.md", doc(size, tech))
    save("syn_nested_256k.md", doc(256_000, {"list": 4, "quote": 4, "para": 1}))
    save("syn_images_links_256k.md", doc(256_000, {"para": 1, "reference": 2, "heading": 1}))
    save("syn_code_unicode_256k.md", doc(256_000, {"code": 3, "para": 2, "heading": 1}, u=0.6))
    save("syn_inline_heavy_256k.md", "\n\n".join(para(60, u=0.2) for _ in range(900)) + "\n")

    # Generate each paragraph independently.
    for label, size in [("1m", 1_000_000), ("16m", 16_000_000)]:
        ps, n = [], 0
        while n < size:
            p = "\n".join(words(14) for _ in range(rnd.randint(3, 9)))
            ps.append(p)
            n += len(p) + 2
        save(f"syn_plaintext_{label}.md", "\n\n".join(ps) + "\n")

    # Depth and line endings.
    save(
        "syn_deep_quote_list.md",
        "".join("> " * d + f"level {d} *{word()}*\n" + "> " * d + "\n" for d in range(1, 60))
        + "\n"
        + "".join("  " * d + f"- item {d} `{word()}`\n" for d in range(40))
        + "\n",
    )
    save("syn_no_trailing_newline.md", "# Title\n\nlast paragraph without newline")
    save(
        "syn_crlf_tabs.md",
        "# T\r\n\r\n-\titem one\r\n-\titem two\r\n\r\n\tcode with tab\r\n\r\n> quote\r\n> more\r\n",
    )
    save("syn_empty.md", "")

    # Fixed edge cases from the independent evaluation.
    N = 20_000
    save("path_open_brackets.md", "[" * N + "\n")
    save("path_nested_brackets.md", "[" * N + "a" + "]" * N + "\n")
    save("path_emph_openers.md", "*a " * N + "\n")
    save("path_emph_mixed.md", "*a_ " * N + "\n")
    save("path_backticks.md", "".join("`" * (i % 200 + 1) + "x " for i in range(4000)) + "\n")
    save("path_link_openers.md", "[a](<" * N + "\n")
    save("path_quotes_deep.md", "> " * 5000 + "deep\n")
    save("path_html_comment_open.md", "<!-- " * N + "\n")
    save("path_entities.md", "&amp;&copy;&#35;&bogus;" * N + "\n")
    save(
        "path_refdefs.md",
        "".join(f"[r{i}]: /u{i}\n" for i in range(N))
        + "\n"
        + " ".join(f"[r{i}]" for i in range(0, N, 3))
        + "\n",
    )


def verify(folder):
    lines = Path(__file__).with_name("SHA256SUMS").read_text(encoding="ascii").splitlines()
    expected = {name: digest for digest, name in (line.split() for line in lines)}
    if len(expected) != 30 or {p.name for p in folder.iterdir()} != set(expected):
        raise SystemExit(f"Expected exactly the 30 files listed in SHA256SUMS in {folder}")
    for name, digest in expected.items():
        path = folder / name
        if not path.is_file() or path.is_symlink():
            raise SystemExit(f"Expected a regular file at {path}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"SHA-256 mismatch for {path}")


def prepare(output):
    if output.exists() and not output.is_dir():
        raise SystemExit(f"Expected a directory at {output}")
    if output.exists() and any(output.iterdir()):
        verify(output)
        return

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp) / "inputs"
        stage.mkdir()
        for name, url in SOURCES.items():
            subprocess.run(
                [
                    "curl",
                    "-q",
                    "-fsSL",
                    "--proto",
                    "=https",
                    "--retry",
                    "3",
                    "--max-time",
                    "60",
                    "--output",
                    str(stage / name),
                    url,
                ],
                check=True,
            )
        generate(stage)
        verify(stage)
        stage.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    prepare(args.output_directory)
    print(f"Verified 30 independent inputs in {args.output_directory}")
