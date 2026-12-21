# rxmd 0.1.1 benchmarks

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
