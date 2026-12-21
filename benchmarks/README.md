# rxmd 0.1.1 benchmarks

## Performance

[rxmd 0.1.1](https://github.com/chigwell/rattlex-markdown-cli/releases/tag/v0.1.1) rendered **4 MiB of plain text in 6 ms**. cmark 0.31.2 took 10 ms. On the 1 MiB guide with links, code and multilingual text, cmark finished in 17 ms and rxmd took 21 ms.

[One Linux runner](https://github.com/chigwell/rattlex-markdown/actions/runs/50846081655) ran each command 11 times with one CPU and 4 GiB of memory. Times are medians in milliseconds, including process startup and I/O. Lower is faster. Each chart panel has its own scale.

![Median CLI time for rxmd and cmark on four inputs](charts/cmark.png)

| CLI | Guide 128 KiB | Guide 1 MiB | README 1 MiB | Text 1 MiB | Text 4 MiB | Text 10 MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **rxmd 0.1.1** | **4** | **21** | **10** | **2** | **6** | **20** |
| cmark 0.31.2 | 3 | 17 | 8 | 3 | 10 | 27 |
| cmark 0.30.2 | 3 | 19 | 9 | 3 | 11 | 28 |
| cmark-gfm | 3 | 21 | 8 | 3 | 11 | 28 |
| MD4C 0.6.0 | 1 | 6 | different HTML | 2 | 8 | 19 |
| pulldown-cmark | 2 | 9 | 5 | 3 | 8 | 17 |
| Python-Markdown* | 133 | — | — | 208 | — | — |
| markdown-it | 194 | — | — | 119 | — | — |
| league/commonmark | 114 | — | — | 59 | — | — |

*Python-Markdown omitted the final newline on both inputs. Dashes mark unmeasured cases. MD4C produced different README bytes. All other reported times correspond to byte-identical HTML.*

### CLI startup and conversion

On the 128 KiB guide the Python-Markdown CLI took 133 ms and rxmd took 4 ms, about **33×** apart. This includes interpreter startup. A long-running application can see a different ratio.

![Median time for a single conversion with rxmd, cmark, PHP, Python and JavaScript](charts/cli.png)

### Native engines

The geometric mean of cmark 0.31.2 time divided by rxmd time was **1.50×** across three plain text inputs and **1.09×** across all six. Each input has equal weight. The timer resolution was 1 ms, so small differences on short runs warrant caution. The plain text scanner handles simple ASCII paragraphs. Rich markup uses the general parser.

![Native CLI medians for mixed markup and plain text](charts/native.png)

The largest stress test matched cmark on **512 MiB** of text in 1.10 s with 1,325,604 KiB peak RSS. See [the stress log](results/v0.1.1/stress.txt).


## Results and environment

The Intel Xeon 6975P-C runner hosted the release binary. The [archive checksum](results/v0.1.1/SHA256SUMS) matches the [published runtime](https://github.com/chigwell/rattlex-markdown-cli/releases/tag/v0.1.1). The separate AnTT build was excluded from timing.

[Throughput and peak RSS](results/v0.1.1/report.md) · [Individual samples](results/v0.1.1/results.txt) · [Package versions and CPU](results/v0.1.1/environment.txt) · [Stress tests](results/v0.1.1/stress.txt)

## How to reproduce the measurements

[Build 50843809716](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50843809716) supplies the Linux x86-64 runtime binary. The [workflow](../.github/workflows/benchmark.yml) verifies its SHA-256, builds [the comparison image](Dockerfile) and runs all engines with one CPU and 4 GiB of memory. The [Rattlex harness](bench.rt) generates inputs, compares HTML bytes and summarizes timings.

- The guide mixes links, emphasis, inline code, headings and Unicode text.
- The README repeats complete copies of a [fixed document](https://github.com/chigwell/rattlex-markdown/blob/81fed77fa84c6ae8b98ebbea83802bd45b06e5c9/README.md) with blank-line padding.
- The text inputs contain single-line ASCII paragraphs. Above 8 MiB rxmd uses a temporary file the size of the input.

Each median covers 11 fresh processes in rotating order. Elapsed time includes startup, stdin, parsing, rendering and stdout redirected to /dev/null. Timer resolution is 1 ms. A separate run measures peak RSS and compares complete HTML output with cmark 0.31.2. Both cmark and rxmd use `--unsafe` with extensions off. Use trusted inputs only.

While the build artifact remains available, run the workflow with

```sh
gh workflow run benchmark.yml -R chigwell/rattlex-markdown --ref main -f run=50843809716
```
