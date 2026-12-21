# rxmd 0.1.4 benchmarks

## Performance

[The native benchmark](https://github.com/chigwell/rattlex-markdown/actions/runs/50892652729) ran five CLIs on 40 inputs. The first ten also ran through Python-Markdown, markdown-it and PHP League CommonMark. Each successful measurement uses 21 timed processes after a separate output and memory check. The 5,000-quote case hit rxmd's default depth limit. It has zero timed runs for rxmd.

[All medians, throughput and RSS](results/v0.1.4/report.md) · [Samples in seconds](results/v0.1.4/results.txt) · [Bytes and input SHA-256](results/v0.1.4/inputs.txt) · [Environment](results/v0.1.4/environment.txt) · [Runtime archive checksum](results/v0.1.4/SHA256SUMS)

### Byte-identical HTML

A win requires a lower median and exactly the same HTML bytes as cmark. Different denominators reflect different sets of matching inputs. Real documents, synthetic documents and stress cases partition the 30 [independent inputs](independent/).

| Group | vs cmark | vs cmark-gfm | vs MD4C | vs pulldown-cmark |
| --- | ---: | ---: | ---: | ---: |
| Original ten | 10/10 | 10/10 | 8/8 | 10/10 |
| Independent documents | 29/29 | 29/29 | 10/17 | 18/24 |
| All inputs | 39/39 | 39/39 | 18/25 | 28/34 |
| Six real documents | 6/6 | 6/6 | 1/1 | 3/4 |
| Synthetic | 14/14 | 14/14 | 4/7 | 10/14 |
| Stress cases | 9/9 | 9/9 | 5/9 | 5/6 |

Each ratio divides the other program's time by rxmd's. The geometric mean gives each matching file equal weight. Native results cover the full suite. Script results cover the original ten.

| Compared with | rxmd wins | Geometric mean | Range |
| --- | ---: | ---: | ---: |
| cmark 0.31.2 | 39/39 | 2.184× | 1.097–12.936× |
| cmark-gfm | 39/39 | 2.302× | 1.203–10.100× |
| MD4C 0.6.0 | 18/25 | 1.400× | 0.491–4.066× |
| pulldown-cmark | 28/34 | 1.542× | 0.719–6.066× |
| Python-Markdown | — | — | — |
| markdown-it | 10/10 | 92.728× | 25.935–211.443× |
| PHP League CommonMark | 7/7 | 76.157× | 25.444–180.289× |

rxmd had a lower median on every comparable file against cmark in this run. MD4C matched cmark on 1 of the six real documents. See the marked times below for comparisons where output differed.

![Timing for native programs on four original documents, each panel with its own scale.](charts/native.png)

### Original workloads

Median milliseconds per invocation, including startup. **Bold** marks the lowest median with byte-identical HTML. † marks different output, excluded from the win counts.

| Document | Bytes | rxmd 0.1.4 | cmark 0.31.2 | cmark-gfm | MD4C 0.6.0 | pulldown-cmark |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Guide 128 KiB | 131,072 | **0.831** | 2.405 | 2.693 | 1.244 | 1.699 |
| Guide 1 MiB | 1,048,576 | **3.710** | 16.353 | 16.903 | 5.915 | 8.561 |
| README 1 MiB | 1,048,576 | **2.805** | 7.383 | 7.750 | 3.965† | 4.711 |
| Text 1 MiB | 1,048,576 | **1.253** | 2.885 | 3.110 | 2.362 | 2.513 |
| Text 4 MiB | 4,194,304 | **3.667** | 9.822 | 10.488 | 7.455 | 7.208 |
| Text 10 MiB | 10,485,760 | **11.661** | 24.253 | 25.170 | 17.651 | 15.404 |
| Manual 182 KiB | 186,368 | **1.285** | 2.404 | 2.440 | 1.525† | 1.892 |
| Varied 1 MiB | 1,048,576 | **3.514** | 18.696 | 17.760 | 5.703 | 8.209 |
| Nested 1 MiB | 1,048,576 | **7.174** | 37.787 | 45.105 | 11.673 | 18.072 |
| Images 1 MiB | 1,048,576 | **5.904** | 28.850 | 32.577 | 9.533 | 14.714 |

![cmark times divided by rxmd times on ten documents.](charts/cmark.png)

### Independent documents

Median milliseconds per invocation, including startup. **Bold** marks the lowest median with byte-identical HTML. † marks different output, excluded from the win counts. The filenames preserve the evaluation's original size labels. The bytes column shows actual lengths.

| Document | Bytes | rxmd 0.1.4 | cmark 0.31.2 | cmark-gfm | MD4C 0.6.0 | pulldown-cmark |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Awesome README | 78,330 | **0.809** | 1.384 | 1.551 | 1.058† | 1.249 |
| CommonMark spec | 205,025 | **2.396** | 2.754 | 2.925 | 1.776† | 1.885† |
| Node.js README | 44,010 | 1.322 | 1.463 | 1.591 | 1.012† | **1.251** |
| pandas README | 3,045 | **0.433** | 0.548 | 0.642 | 0.548 | 0.700 |
| React changelog | 293,193 | **3.440** | 4.329 | 4.543 | 2.401† | 2.930† |
| Rust README | 3,304 | **0.461** | 0.554 | 0.653 | 0.554† | 0.704 |

| Document | Bytes | rxmd 0.1.4 | cmark 0.31.2 | cmark-gfm | MD4C 0.6.0 | pulldown-cmark |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `syn_code_unicode_256k` | 258,591 | 2.764 | 3.300 | 3.511 | **2.336** | 2.546 |
| `syn_crlf_tabs` | 68 | **0.371** | 0.499 | 0.607 | 0.514† | 0.651 |
| `syn_deep_quote_list` | 10,544 | **0.382** | 0.622 | 0.761 | 0.570† | 0.741 |
| `syn_empty` | 0 | **0.334** | 0.482 | 0.579 | 0.501 | 0.643 |
| `syn_images_links_256k` | 258,469 | 3.478 | 6.059 | 6.028 | **3.242** | 3.676 |
| `syn_inline_heavy_256k` | 1,428,188 | 13.909 | 21.553 | 22.171 | **11.433** | 13.927 |
| `syn_nested_256k` | 262,324 | 3.713 | 4.266 | 4.660 | 2.572† | **2.926** |
| `syn_no_trailing_newline` | 39 | **0.358** | 0.503 | 0.599 | 0.525 | 0.663 |
| `syn_plaintext_16m` | 16,000,343 | **26.957** | 74.579 | 90.143 | 39.595 | 35.804 |
| `syn_plaintext_1m` | 1,000,336 | **1.947** | 5.014 | 5.604 | 2.991 | 3.086 |
| `syn_techdoc_1m` | 1,014,164 | 11.346 | 15.676 | 15.236 | 7.718† | **8.383** |
| `syn_techdoc_4k` | 15,952 | **0.643** | 0.802 | 0.880 | 0.692† | 0.861 |
| `syn_techdoc_64k` | 67,224 | **1.306** | 1.531 | 1.673 | 1.126† | 1.358 |
| `syn_techdoc_8m` | 8,050,073 | 83.390 | 109.254 | 126.864 | 56.670† | **59.990** |

| Document | Bytes | rxmd 0.1.4 | cmark 0.31.2 | cmark-gfm | MD4C 0.6.0 | pulldown-cmark |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `path_backticks` | 410,001 | 1.880 | 2.063 | 2.467 | **1.322** | 1.560† |
| `path_emph_mixed` | 80,001 | **0.901** | 11.655 | 9.100 | 1.709 | 4.450† |
| `path_emph_openers` | 60,001 | **0.649** | 5.927 | 4.871 | 1.162 | 2.707† |
| `path_entities` | 460,001 | 6.697 | 13.290 | 12.370 | 6.637 | **6.421** |
| `path_html_comment_open` | 100,001 | **0.491** | 0.746 | 0.891 | 0.711 | 0.832 |
| `path_link_openers` | 100,001 | 4.792 | 10.881 | 8.651 | **2.354** | 5.600 |
| `path_nested_brackets` | 40,002 | **0.437** | 4.475 | 3.789 | 1.777 | 2.651 |
| `path_open_brackets` | 20,001 | **0.402** | 3.112 | 2.548 | 1.356 | 1.660 |
| `path_quotes_deep` | 10,005 | Limit | 0.990 | 1.326 | 0.836 | 1.063 |
| `path_refdefs` | 394,078 | 6.593 | 11.120 | 11.295 | **5.394** | 7.422 |

![Time and ratio for all 30 independent inputs.](charts/independent.png)

### Scaling and depth

The first row is the original mixed-emphasis file. Each following row doubles the repetition count of `*a_ ` before one final LF. All three commands produced identical output. Values are milliseconds. The larger inputs and the opt-in depth check are [separate diagnostics](results/v0.1.4/diagnostics.txt), excluded from the scores.

| Repetitions | rxmd 0.1.4 | cmark 0.31.2 | MD4C 0.6.0 |
| ---: | ---: | ---: | ---: |
| 20,000 | 0.901 | 11.655 | 1.709 |
| 40,000 | 1.410 | 22.591 | 2.821 |
| 80,000 | 2.366 | 45.072 | 5.057 |
| 160,000 | 4.248 | 91.384 | 9.453 |

An eightfold input increase changed rxmd wall time by 4.71×. The parser remembers failed searches by delimiter class and link scope. These samples describe this input family only.

For 5,000 adjacent quote markers on a single line, `rxmd --unsafe --max-depth 5000` returned the exact cmark HTML in **0.483 ms**. cmark took 1.003 ms and MD4C took 0.835 ms. The default remains 128. A refusal is never ranked as a conversion.

### Memory

Peak resident memory in MiB, measured in a separate process with GNU time. † marks different HTML.

| Input | rxmd 0.1.4 | cmark | cmark-gfm | MD4C | pulldown-cmark |
| --- | ---: | ---: | ---: | ---: | ---: |
| `syn_techdoc_1m` | 9.7 | 9.5 | 17.2 | 4.2† | 8.1 |
| `syn_techdoc_8m` | 53.8 | 65.8 | 127.2 | 20.4† | 41.4 |
| `syn_plaintext_16m` | 24.4 | 69.3 | 113.8 | 33.9 | 33.8 |
| `path_emph_mixed` | 1.1 | 14.5 | 17.6 | 2.7 | 6.7† |

The [large-text check](results/v0.1.4/stress.txt) ran once per size. At 512 MiB rxmd took 0.63 s and used 536,296 KiB peak RSS, with output identical to cmark. Fields are input KiB, seconds, peak KiB and output status.

### Interpreter startup

The [script table](../README.md#python-javascript-and-php) includes process startup and imports. Python-Markdown omitted a final newline on seven inputs and produced other differences on three. Reusing an interpreter can change the ratios.

![Guide conversion including process startup, with Python's omitted final newline marked.](charts/cli.png)

### Second host

A separate Linux x86-64 VPS with an AMD EPYC processor used one logical CPU and 21 rotating trials per successful conversion. The VPS and workflow executables had the same SHA-256 digest. [VPS samples](results/v0.1.4/vps.txt) contain only the current rxmd and the four native reference programs. Each line lists the file, program, HTML status, peak KiB and elapsed nanoseconds. LF-only means that removing LF bytes eliminated the difference. Only exact results qualify. All preceding tables use only GitHub runner measurements.

| Group | vs cmark | vs cmark-gfm | vs MD4C | vs pulldown-cmark |
| --- | ---: | ---: | ---: | ---: |
| Original ten | 10/10 | 10/10 | 7/8 | 10/10 |
| Independent documents | 29/29 | 29/29 | 11/17 | 15/24 |
| All inputs | 39/39 | 39/39 | 18/25 | 25/34 |
| Six real documents | 6/6 | 6/6 | 1/1 | 3/4 |

rxmd had a lower median than cmark on all comparable VPS inputs. MD4C led on 10 MiB of text on the VPS (51.62 ms versus 55.01 ms for rxmd). The GitHub runner reversed that order. A small gap can change sign with scheduling and CPU load.

## Method

The [workflow](https://github.com/chigwell/rattlex-markdown/blob/b75000a961fcc6771b97d3487a9927db65bf0b11/.github/workflows/benchmark.yml) verified the archive from [CLI CI](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50890591964) and ran the [comparison image](Dockerfile) offline on Intel(R) Xeon(R) 6975P-C, with a one-CPU quota and 4 GiB memory limit. The [harness](bench.rt) prepares the ten fixed inputs. The [independent generator](independent/) verifies the other 30 by SHA-256. The [measurement script](measure.sh) rotates the command order, reads each file through stdin and sends HTML to `/dev/null`. Bash samples wall time with its microsecond clock. Rates use actual input bytes.

| Program | Build or Debian package version | Invocation |
| --- | --- | --- |
| rxmd | 0.1.4 | `rxmd --unsafe` |
| cmark | 0.31.2 | `cmark-0312 --unsafe` |
| cmark-gfm | 0.29.0.gfm.6-6 | `cmark-gfm --unsafe` |
| MD4C | 0.6.0 | `md2html --commonmark --xhtml` |
| pulldown-cmark | 0.9.2-1+b2 | `pulldown-cmark` |
| Python-Markdown | 3.4.1-2+deb12u1 | `markdown_py` |
| markdown-it | 22.2.3+dfsg+~12.2.3-2 | Node.js with the `commonmark` preset |
| PHP League CommonMark | 2.3.9-1+deb12u1 | PHP with `CommonMarkConverter` |

Use `--unsafe` only with trusted Markdown. One-shot HTML conversion includes startup, parsing and output. Safe mode, extensions, editable trees and in-process parsing can have different costs.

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
