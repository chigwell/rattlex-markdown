# rattlex-markdown

Parse UTF-8 Markdown into an editable [document tree](https://github.com/chigwell/rattlex-markdown-ast) in Rattlex. Use [rxmd](https://github.com/chigwell/rattlex-markdown-cli) to convert files or stdin to HTML and versioned JSON.

**CommonMark 0.31.2 — 652/652 examples** in [library CI](https://github.com/chigwell/rattlex-markdown/actions/runs/50862446092) and [CLI CI](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50862533102). The [integration suite](integration/main.rt) compares the exact UTF-8 bytes of each HTML fragment in trusted-input mode. This 0.x runtime preview has partial [formal verification](VERIFICATION.md).

[Download rxmd for Linux x86-64 with AVX2](https://github.com/chigwell/rattlex-markdown-cli/releases/tag/v0.1.3) or install the libraries below. The CLI defaults to escaped HTML and filtered links. Use `--unsafe` only with trusted Markdown.

## Run rxmd 0.1.3

```sh
rxmd README.md > README.html
rxmd --standalone --output index.html README.md
rxmd --ast README.md
```

[CLI options](https://github.com/chigwell/rattlex-markdown-cli#html-and-json) · [Benchmark method](benchmarks/)

## Performance

[rxmd 0.1.3](https://github.com/chigwell/rattlex-markdown-cli/releases/tag/v0.1.3) rendered HTML faster than cmark 0.31.2 on **10/10 inputs** in [one Linux x86-64 run](https://github.com/chigwell/rattlex-markdown/actions/runs/50868818334). The HTML matched byte for byte. On 1 MiB documents, cmark took **5.23×** as long for images and **5.58×** as long for nested markup. The parser now handles common image descriptions, nested emphasis, lists and quotes without building the whole document tree.

![Median times and cmark time divided by rxmd time across ten workloads. Ratios over one favor rxmd.](benchmarks/charts/cmark.png)

### Native CLIs

Median milliseconds for 21 fresh processes per cell, including startup, stdin and HTML output to `/dev/null`. **Bold** marks the lowest median among identical outputs. The run used trusted input, disabled extensions and passed `--unsafe` to rxmd, cmark and cmark-gfm.

| Input | rxmd 0.1.3 | cmark 0.31.2 | cmark-gfm | MD4C 0.6.0 | pulldown-cmark |
| --- | ---: | ---: | ---: | ---: | ---: |
| Guide 128 KiB | **1.417** | 4.005 | 4.590 | 1.936 | 2.824 |
| Guide 1 MiB | **5.620** | 25.352 | 30.898 | 9.039 | 14.051 |
| README 1 MiB | **4.535** | 12.028 | 12.791 | — | 7.902 |
| Text 1 MiB | **2.294** | 4.948 | 5.639 | 3.802 | 4.512 |
| Text 4 MiB | **6.514** | 16.620 | 19.275 | 12.325 | 13.030 |
| Text 10 MiB | **17.906** | 41.406 | 47.539 | 30.192 | 28.467 |
| Manual 182 KiB | **1.777** | 3.613 | 3.719 | — | 2.868 |
| Varied 1 MiB | **5.431** | 28.344 | 32.870 | 9.014 | 13.966 |
| Nested 1 MiB | **10.751** | 59.969 | 82.001 | 18.295 | 29.515 |
| Images 1 MiB | **8.969** | 46.894 | 62.526 | 15.151 | 24.705 |

rxmd had the lower median against cmark-gfm on **10/10**, pulldown-cmark on **10/10** and MD4C on **8/8** comparable inputs. MD4C produced different HTML for the README and manual (—). On a [second host](benchmarks/#byte-identical-html), MD4C led on 10 MiB of plain text.

### Python, JavaScript and PHP

On the 1 MiB guide, rxmd took **5.620 ms**. Python-Markdown took **188.8×** as long, markdown-it **115.2×** and PHP League CommonMark **150.6×**. These times include interpreter startup and loading the library. Reusing an interpreter can change the ratios.

The three comparison columns show milliseconds and the ratio to rxmd time. Python-Markdown† omitted the final newline in all seven cases shown for it. A dash marks other HTML differences. Only exact matches count toward wins.

| Input | rxmd 0.1.3 | Python-Markdown† | markdown-it | PHP League CommonMark |
| --- | ---: | ---: | ---: | ---: |
| Guide 128 KiB | 1.417 | 192.470 (135.8×) | 292.197 (206.2×) | 146.949 (103.7×) |
| Guide 1 MiB | 5.620 | 1061.136 (188.8×) | 647.325 (115.2×) | 846.556 (150.6×) |
| README 1 MiB | 4.535 | — | 588.142 (129.7×) | — |
| Text 1 MiB | 2.294 | 306.336 (133.5×) | 176.374 (76.9×) | 70.290 (30.6×) |
| Text 4 MiB | 6.514 | 1021.375 (156.8×) | 297.243 (45.6×) | 184.925 (28.4×) |
| Text 10 MiB | 17.906 | 2463.955 (137.6×) | 432.307 (24.1×) | 392.158 (21.9×) |
| Manual 182 KiB | 1.777 | — | 203.309 (114.4×) | — |
| Varied 1 MiB | 5.431 | 1059.375 (195.1×) | 612.034 (112.7×) | 841.015 (154.9×) |
| Nested 1 MiB | 10.751 | 2908.422 (270.5×) | 1149.852 (107.0×) | — |
| Images 1 MiB | 8.969 | — | 927.090 (103.4×) | 1747.716 (194.9×) |

[Versions, peak memory, raw measurements and reproduction steps](benchmarks/)

## Use the library

Install [Rattlex v0.0.1](https://github.com/chigwell/rattlex#install-a-release) on x86-64 Linux with AVX2. In an existing [rpack](https://github.com/chigwell/rpack) project, add the parser and renderer.

```sh
rpack add rattlex_markdown --git https://github.com/chigwell/rattlex-markdown.git --version '^0.1.3'
rpack add rattlex_markdown_html --git https://github.com/chigwell/rattlex-markdown-html.git --version '^0.1.2'
```

Add `@rattlex_markdown//:rattlex_markdown` and `@rattlex_markdown_html//:rattlex_markdown_html` to the consumer's Bazel dependencies. The current consumer needs `proved = False`.

```rattlex
use rattlex_markdown::{Options, Parser};
use rattlex_markdown_html::render;

fn main() {
    let mut parser = Parser::new(Options::default());
    parser.feed(b"Read [docs].\n").unwrap();
    parser.feed(b"\n[docs]: /guide\n").unwrap();
    let document = parser.finish().unwrap();
    assert_eq!(render(&document, true), "<p>Read <a href=\"/guide\">docs</a>.</p>\n");
}
```

For a single string use `rattlex_markdown::parse(text)`. A parser accepts arbitrary byte boundaries, including splits in CRLF and multibyte scalars. Invalid UTF-8 is an error at the first offending sequence. A failed parser cannot resume. Output waits until all link definitions are known.

Source byte offsets are zero-based with an exclusive end. Lines and columns start at one. Columns count Unicode scalar values, with tab stops every four columns. CRLF occupies two bytes and counts as a single line ending. Generated nodes have all-zero spans.

## Render without editing

Use `finish_with` when you only need HTML. Pass the same
policy to the event buffer and the tree renderer.

```rattlex
use rattlex_markdown::{Options, Output, Parser};
use rattlex_markdown_html::{Html, try_render_with};

fn main() {
    let mut parser = Parser::new(Options::default());
    parser.feed(b"Read **this**.").unwrap();
    let html = match parser.finish_with(Html::new(true, true, false)).unwrap() {
        Output::Events(buffer) => buffer.finish(),
        Output::Tree(doc) => try_render_with(&doc, true, true, false).unwrap(),
    };
    assert_eq!(html, "<p>Read <strong>this</strong>.</p>\n");
}
```

The parser can render ordinary paragraphs, headings, tight lists, quotes
and fenced code directly. The block parser handles other containers and
reference definitions. Only ambiguous inline content needs the full
tokenizer. Image descriptions use escaped text, even for nested markup.
The sink buffers output privately until EOF, so a retry cannot duplicate a
prefix on stdout. GFM and extensions use the tree. Use `finish()` to obtain
editable nodes and source positions.

## Limits and extensions

The default input limit is 512 MiB, with a threshold of 8 MiB for switching to a private, immediately unlinked temporary file. The parser validates incoming chunks, then resolves blocks and inline syntax at EOF. Lines, references and tree nodes still need memory proportional to the document. Adjust `max_bytes`, `spool_threshold`, `max_nodes` (2 million by default) and `max_depth` (128 by default, block recursion capped at 256). These are logical limits. They cannot guarantee a specific peak RSS.

Once the threshold is crossed, `max_spool_bytes` applies to the entire input, including the prefix previously buffered in memory. It defaults to 512 MiB. Set it to zero to reject any document that would need a temporary file.

- `Options.gfm` enables tables, tasks, strikethrough, URL autolinks and renderer tag filtering. This profile has focused tests and does not claim full GFM conformance.
- `Options.extensions` adds leading YAML-style front matter as raw metadata, inline dollar math, footnotes, heading IDs and a standalone `[TOC]` marker. Math stores the expression and leaves typesetting to the client. Definitions are numbered in source order.
- Select rendering policy separately. The exact CommonMark checks enable raw HTML and allow all URI schemes. Use the renderer's safe mode for untrusted Markdown.

## Reproduce the tests

The checkout should be next to `rattlex/` (the release tree). Use rpack 0.2.0 and Bazel 9.3.1. The integration project depends on both parser and renderer. The parser itself never imports the renderer.

```sh
rpack check
bazel run //tests:suite
bazel run //tests:stress
cd integration
rpack check
curl -fsSL https://spec.commonmark.org/0.31.2/spec.json -o spec.json
echo 'd431b29d97b6f73e69d547109cf5081578fac931e72afe95639ebe766c1b2a20  spec.json' | sha256sum -c -
bazel run //:commonmark -- "$PWD/spec.json" chunks
```

The suite checks all 652 IDs and compares complete trees after feeding one byte at a time and deterministic random chunks, both in memory and on disk. It also tries every single split for inputs up to 32 bytes. The [specification and examples](https://spec.commonmark.org/0.31.2/) are by John MacFarlane under CC BY-SA 4.0. The fixture is downloaded separately.

## Proof scope

`bazel build //verify:all` checks the delimiter decisions and byte-limit arithmetic in [the shared kernel](src/kernel.rt). The complete tokenizer, block rules, storage, AST, JSON, renderer and executable do not yet have a checked end-to-end theorem. In particular, no verified performance or memory-safety claim is made for a runtime build. See the [Rattlex trust model](https://github.com/chigwell/rattlex/blob/main/rattlex/docs/THREAT_MODEL.md).

[MIT](LICENSE)

## Extension coverage

The [extension runner](integration/gfm.rt) checks 24 HTML outputs and one crash-only case from [cmark-gfm's extension suite](https://github.com/github/cmark-gfm/blob/7fe8904ee31fa24b772ae565c4908b1394850de6/test/extensions.txt) by Yuki Izumi (CC BY-SA 4.0). It covers tables, strikethrough, autolinks, tag filtering and task lists. The separate footnote and interoperability sections use a different extension profile and are outside this count.

## Development checks

On main, `bazel build --jobs=1 //:rattlex_markdown.proved` checks the parser
with proof-enabled tree, Unicode and entity dependencies. This selection
excludes the JSON importer, which the parser never calls. The source parser
is identical to the runtime target. The Rust dialect of Rattlex has permissive
default I/O contracts. This check alone cannot establish the grammar,
termination or stream equivalence properties in [the verification notes](VERIFICATION.md).
