# rxmd 0.1.3 benchmarks

## Performance

[Eight programs on one machine](https://github.com/chigwell/rattlex-markdown/actions/runs/50868818334) converted ten Markdown documents to HTML. Each of the 80 combinations has 21 timed runs and a separate check for HTML bytes and peak resident memory. The [published rxmd executable](https://github.com/chigwell/rattlex-markdown-cli/releases/tag/v0.1.3) matched cmark 0.31.2 on all ten.

[All median times](../README.md#performance) · [Throughput and peak RSS](results/v0.1.3/report.md) · [Raw timings](results/v0.1.3/results.txt) · [CPU and package versions](results/v0.1.3/environment.txt) · [Archive checksum](results/v0.1.3/SHA256SUMS)

![Native CLI times on a guide, plain text, nested markup and an image-heavy document. Each panel has its own scale.](charts/native.png)

### Byte-identical HTML

A win means rxmd took less time at the median. Each ratio is the other program's median divided by rxmd's median on the same input. Values above 1 favor rxmd. The geometric mean gives equal weight to each matching input. The range shows how much the ratio changes by document. Each program has its own set of qualifying inputs.

| Compared with | rxmd wins | Geometric mean | Range |
| --- | ---: | ---: | ---: |
| cmark 0.31.2 | 10/10 | 3.254× | 2.03–5.58× |
| cmark-gfm | 10/10 | 3.815× | 2.09–7.63× |
| MD4C 0.6.0 | 8/8 | 1.652× | 1.37–1.89× |
| pulldown-cmark | 10/10 | 2.105× | 1.59–2.75× |
| markdown-it | 10/10 | 90.582× | 24.14–206.21× |
| PHP League CommonMark | 7/7 | 70.871× | 21.90–194.86× |

MD4C produced different HTML on the README and manual. PHP League CommonMark differed on both of those and on nested markup. The raw report retains all excluded times and memory readings.

**The host matters.** In a separate check on a Linux x86-64 VPS, the same rxmd executable beat cmark on all ten files and MD4C on seven of eight comparable files. On 10 MiB of plain text, MD4C took 52.941 ms and rxmd took 59.892 ms. That check pinned the processes to one logical CPU and rotated the order of four programs over 21 passes. The tables and figures use only the eight-program run linked above.

![Median time for rxmd and cmark on all ten inputs](charts/cmark.png)

### Interpreter startup and conversion

The [full table](../README.md#python-javascript-and-php) includes command startup, imports, conversion and output. On the 1 MiB guide, markdown-it and PHP League CommonMark produced exactly the same bytes as rxmd. Python-Markdown omitted the final newline on seven inputs, including both guides, and differed more substantially on the README, manual and images. It has no byte-identical results in this suite.

![Guide conversion on the command line with rxmd, Python-Markdown, markdown-it and PHP League CommonMark. Each panel has its own scale.](charts/cli.png)

### Large text inputs

The [separate stress test](results/v0.1.3/stress.txt) recorded one conversion per size and compared the HTML with cmark. rxmd rendered 512 MiB of plain text in 1.46 s with 536,340 KiB peak RSS. Each line lists input KiB, elapsed seconds, peak KiB and output status. Deeply nested documents can require more memory.

## Method

The [workflow at the measured revision](https://github.com/chigwell/rattlex-markdown/blob/72b382ac273aee665431554f578d4339c301713d/.github/workflows/benchmark.yml) checked the [runtime archive from CLI CI](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50862533102) against its SHA-256 checksum. The release archive contains that same executable. The [comparison image](Dockerfile) ran without network access on an AMD EPYC 7763 with a one-CPU quota and a 4 GiB memory limit.

The [Rattlex harness](bench.rt) generates each input once. The first invocation of each command writes HTML to disk and records peak RSS. The 21 timed passes then rotate the order of the eight commands. Each command reads the same file on stdin, starts in a fresh process and writes HTML to `/dev/null`. Bash records elapsed wall time with its microsecond clock. Small gaps can reflect host load and scheduling.

| Program | Build or Debian package version | Invocation |
| --- | --- | --- |
| rxmd | 0.1.3 | `rxmd --unsafe` |
| cmark | 0.31.2 | `cmark-0312 --unsafe` |
| cmark-gfm | 0.29.0.gfm.6-6 | `cmark-gfm --unsafe` |
| MD4C | 0.6.0 | `md2html --commonmark --xhtml` |
| pulldown-cmark | 0.9.2-1+b2 | `pulldown-cmark` |
| Python-Markdown | 3.4.1-2+deb12u1 | `markdown_py` with defaults |
| markdown-it | `node-markdown-it` 22.2.3+dfsg+~12.2.3-2 | Node.js with the `commonmark` preset |
| PHP League CommonMark | 2.3.9-1+deb12u1 | PHP with `CommonMarkConverter` |

Use `--unsafe` only with trusted input. These results cover one-shot CLI conversion to HTML on this host. In-process parsing, safe mode, extensions, editable trees and JSON export have different costs.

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
gh release download v0.1.3 -R chigwell/rattlex-markdown-cli \
  -p rxmd-linux-x86_64.tar.gz -D target
(
  cd target
  sha256sum -c ../benchmarks/results/v0.1.3/SHA256SUMS
  tar -xzf rxmd-linux-x86_64.tar.gz ./rxmd
  mv rxmd rxmd-candidate
)
```

Run the Bash commands from **Build the comparison environment** and **Measure fresh processes on native x86-64** in the [workflow](https://github.com/chigwell/rattlex-markdown/blob/72b382ac273aee665431554f578d4339c301713d/.github/workflows/benchmark.yml). Check the recorded Debian versions if rebuilding later. To recreate the figures from the archived samples, run `python3 benchmarks/charts.py` with Matplotlib installed.
