# rxmd 0.1.2 benchmarks

## Performance

[One native Linux run](https://github.com/chigwell/rattlex-markdown/actions/runs/50855141316) compared the [published rxmd runtime](https://github.com/chigwell/rattlex-markdown-cli/releases/tag/v0.1.2) with 0.1.1 and other Markdown CLIs. On the 1 MiB guide, the median fell from 25.836 ms to 4.043 ms. Peak resident memory fell from 26,304 KiB to 3,332 KiB. On the manual and image-heavy document, 0.1.2 took 3.9% and 2.8% longer than 0.1.1.

[All ten inputs](../README.md#performance) · [Timings and peak RSS](results/v0.1.2/report.md) · [Raw samples](results/v0.1.2/results.txt) · [Versions and CPU](results/v0.1.2/environment.txt) · [Archive checksum](results/v0.1.2/SHA256SUMS)

![The guide and plain text favor rxmd. Nested markup and images favor MD4C.](charts/native.png)

### Same-output comparisons

Each count uses the lower median time for a complete CLI conversion. Only byte-for-byte matches with cmark 0.31.2 qualify. The last column is the geometric mean of each competitor's time divided by rxmd 0.1.2 time over the qualifying inputs, with equal weight per input. A ratio above 1 favors rxmd.

| Compared with | rxmd wins on the original six | rxmd wins including four more inputs | Time ratio including the extra inputs |
| --- | ---: | ---: | ---: |
| rxmd 0.1.1 | 6/6 | 8/10 | 2.056× |
| cmark 0.31.2 | 6/6 | 8/10 | 2.011× |
| cmark 0.30.2 | 6/6 | 8/10 | 2.208× |
| cmark-gfm | 6/6 | 9/10 | 2.631× |
| MD4C 0.6.0 | 5/5 | 6/8 | 0.952× |
| pulldown-cmark | 6/6 | 7/10 | 1.224× |

MD4C generated different HTML for the README and manual. Its large advantages on nested markup and images outweigh the other six cases in the geometric mean. A different mix of documents can change the ranking. On the README, rxmd and pulldown-cmark were only 0.304 ms apart.

![The first six workloads are repeated from 0.1.1. Green bars past the line favor rxmd over cmark.](charts/cmark.png)

### Process startup and conversion

The shorter suite also runs Python, JavaScript and PHP. Interpreter startup is included. Python-Markdown omitted the final newline on both inputs. Each chart panel has its own scale.

![Median time to render the guide and plain text with native and interpreted CLIs](charts/cli.png)

### Large text inputs

The [stress run](results/v0.1.2/stress.txt) compares HTML bytes with cmark after each conversion. The largest input was 512 MiB of plain text. rxmd completed it in 0.74 s with 536,324 KiB peak RSS. Each row records one observation in KiB of input, elapsed seconds, peak KiB and output status. A document with many blocks or inline nodes can require substantially more memory.

## Method

The [workflow at the measured revision](https://github.com/chigwell/rattlex-markdown/blob/f0328fbf9b9179ca49298e7973a9502ed7acb3a3/.github/workflows/benchmark.yml) downloads the [runtime build](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50852563484) and [previous release](https://github.com/chigwell/rattlex-markdown-cli/releases/tag/v0.1.1). It verifies the archives and logs both executable hashes. The separate AnTT build is outside the timing comparison.

The [comparison image](Dockerfile) ran on an AMD EPYC 9V45 with a one-CPU quota and 4 GiB of memory. The [Rattlex harness](bench.rt) generates each input once. A separate invocation of each CLI writes HTML to a file for comparison and measures peak RSS. Each timed pass launches a fresh process with stdin redirected from the input and stdout sent to `/dev/null`. The order rotates over 21 passes. The harness takes the median of the 21 wall-clock samples recorded with Bash's microsecond clock. A microsecond timestamp does not guarantee microsecond accuracy.

Both cmark versions, cmark-gfm and rxmd use `--unsafe` for trusted input with extensions disabled. MD4C uses `md2html --commonmark --xhtml`. The results describe one-shot HTML output. They do not establish a speedup for building an editable tree, JSON export, GFM, safe-mode rendering or repeated calls within one process.

### Inputs

- **Guide** repeats 1 KiB sections with a heading, links, code spans, emphasis and Unicode.
- **README** repeats complete copies of a [fixed README](https://github.com/chigwell/rattlex-markdown/blob/81fed77fa84c6ae8b98ebbea83802bd45b06e5c9/README.md) and pads the end with blank lines.
- **Text** uses long ASCII paragraphs. Above 8 MiB rxmd spools the input to a temporary file.
- **Manual** combines six [Rattlex documents](https://github.com/chigwell/rattlex/tree/c351944ed1a33f6303483e3a1129a5496a64f06f/rattlex/docs) with blank-line padding to 182 KiB. The workflow pins the document order and digest.
- **Varied** changes headings, link destinations and paragraph lengths between entries.
- **Nested** combines block quotes, lists, links, nested emphasis and entities.
- **Images** mixes image descriptions containing emphasis with headings and text. It exercises rxmd's full-tree fallback.

### Reproduce the comparison

On native x86-64 Linux with AVX2, Docker and the GitHub CLI, use the commands in the [workflow](../.github/workflows/benchmark.yml). The two public archives and recorded hashes let you prepare the executables locally after the original CI artifacts expire. Run from the repository root.

```sh
set -eu
for version in 0.1.1 0.1.2; do
  dir="target/$version"
  mkdir -p "$dir"
  gh release download "v$version" -R chigwell/rattlex-markdown-cli \
    -p rxmd-linux-x86_64.tar.gz -D "$dir"
  (cd "$dir" && sha256sum -c "../../benchmarks/results/v$version/SHA256SUMS" &&
    tar -xzf rxmd-linux-x86_64.tar.gz ./rxmd)
done
cp target/0.1.1/rxmd target/rxmd-0.1.1
cp target/0.1.2/rxmd target/rxmd-candidate
```

Follow the workflow steps **Build the comparison environment** and **Measure fresh processes on native x86-64** in Bash. Use a fresh target directory for each measurement. To regenerate the figures from the archived samples, run `python3 benchmarks/charts.py` with Matplotlib installed.

The [earlier 0.1.1 report](results/v0.1.1/report.md) used another machine and a millisecond timer. Use the side-by-side measurements above for comparisons between releases.
