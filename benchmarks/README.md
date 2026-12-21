# rxmd benchmarks

The [current results](https://github.com/chigwell/rattlex-markdown#performance)
compare the latest rxmd runtime with cmark, cmark-gfm, MD4C, pulldown-cmark,
Python-Markdown, markdown-it and PHP League CommonMark.

The [workflow](../.github/workflows/benchmark.yml) runs all eight commands
on one Linux x86-64 host. It checks HTML against cmark 0.31.2 and takes the
median of 21 fresh CLI invocations per input. The [harness](bench.rt)
generates the inputs and computes the report. See [archived samples](results/)
for the raw timings, checksums and output differences.

## Inputs

- **Guide** repeats 1 KiB sections with a heading, links, code spans, emphasis and Unicode.
- **README** repeats complete copies of a [fixed README](https://github.com/chigwell/rattlex-markdown/blob/81fed77fa84c6ae8b98ebbea83802bd45b06e5c9/README.md) and pads the end with blank lines.
- **Text** uses long ASCII paragraphs. Above 8 MiB rxmd spools the input to a temporary file.
- **Manual** combines six [Rattlex documents](https://github.com/chigwell/rattlex/tree/c351944ed1a33f6303483e3a1129a5496a64f06f/rattlex/docs) with blank-line padding to 182 KiB. The workflow pins the document order and digest.
- **Varied** changes headings, link destinations and paragraph lengths between entries.
- **Nested** combines block quotes, lists, links, nested emphasis and entities.
- **Images** mixes image descriptions containing emphasis with headings and text.
