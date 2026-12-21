# rxmd 0.1.4 benchmarks

## Performance

[The current report](https://github.com/chigwell/rattlex-markdown/tree/main/benchmarks)
uses five native CLIs on 40 inputs. The original ten also run through
Python-Markdown, markdown-it and PHP League CommonMark. The
[30 independent inputs](independent/) include the exact document snapshots
and seeded workloads from an external evaluation.

The [measurement script](measure.sh) checks output before measuring
21 fresh processes with rotated order, stdin from a file and stdout sent
to /dev/null. A separate pass measures peak RSS. Only successful conversions
with byte-identical HTML count towards wins. The 5,000-quote refusal at
the default depth limit stays visible. A separate diagnostic repeats it
with `--max-depth 5000` and tests emphasis at increasing sizes.

## Inputs

- **Guide** repeats 1 KiB sections with a heading, links, code spans, emphasis and Unicode.
- **README** repeats complete copies of a [fixed README](https://github.com/chigwell/rattlex-markdown/blob/81fed77fa84c6ae8b98ebbea83802bd45b06e5c9/README.md) and pads the end with blank lines.
- **Text** uses long ASCII paragraphs. Above 8 MiB rxmd spools the input to a temporary file.
- **Manual** combines six [Rattlex documents](https://github.com/chigwell/rattlex/tree/c351944ed1a33f6303483e3a1129a5496a64f06f/rattlex/docs) with blank-line padding to 182 KiB. The workflow pins the document order and digest.
- **Varied** changes headings, link destinations and paragraph lengths between entries.
- **Nested** combines block quotes, lists, links, nested emphasis and entities.
- **Images** mixes image descriptions containing emphasis with headings and text.

## Reproduce the comparison

Start in a clean checkout on native x86-64 Linux with AVX2, Docker and the GitHub CLI. To prepare the measured runtime after the CI artifact expires, use the release archive.

```sh
set -eu
mkdir -p target
gh release download v0.1.4 -R chigwell/rattlex-markdown-cli \
  -p rxmd-linux-x86_64.tar.gz -p SHA256SUMS -D target
(
  cd target
  sha256sum -c SHA256SUMS
  tar -xzf rxmd-linux-x86_64.tar.gz ./rxmd
  mv rxmd rxmd-candidate
)
```

Run the Bash commands from **Build the comparison environment** and **Measure fresh processes on native x86-64** in the [workflow](../.github/workflows/benchmark.yml). Check the recorded Debian versions if rebuilding later. To recreate the figures from the archived samples, run `python3 benchmarks/charts.py` with Matplotlib installed.
