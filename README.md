# rattlex-markdown

Parse UTF-8 Markdown into an editable [document tree](https://github.com/chigwell/rattlex-markdown-ast) in Rattlex. Use [rxmd](https://github.com/chigwell/rattlex-markdown-cli) to convert files or stdin to HTML and versioned JSON.

**CommonMark 0.31.2 — 652/652 examples** in [library CI](https://github.com/chigwell/rattlex-markdown/actions/runs/50890584215) and [CLI CI](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50890591964). The [integration suite](integration/main.rt) compares the exact UTF-8 bytes of each HTML fragment in trusted-input mode. This 0.x runtime preview has partial [formal verification](VERIFICATION.md).

[Download rxmd for Linux x86-64 with AVX2](https://github.com/chigwell/rattlex-markdown-cli/releases/tag/v0.1.4) or install the libraries below. The CLI defaults to escaped HTML and filtered links. Use `--unsafe` only with trusted Markdown.

## Run rxmd 0.1.4

```sh
rxmd README.md > README.html
rxmd --standalone --output index.html README.md
rxmd --ast README.md
```

[CLI options](https://github.com/chigwell/rattlex-markdown-cli#html-and-json) · [Benchmark method](benchmarks/)

## Performance

[rxmd 0.1.4](https://github.com/chigwell/rattlex-markdown-cli/releases/tag/v0.1.4) had a lower median than cmark 0.31.2 on **10/10 original inputs** and **29/29 comparable independent inputs** in [one native Linux x86-64 run](https://github.com/chigwell/rattlex-markdown/actions/runs/50892652729). The default depth limit rejected the remaining file, a chain of 5,000 quotes. Each comparison uses 21 fresh processes per program and requires identical HTML.

| Group | vs cmark | vs cmark-gfm | vs MD4C | vs pulldown-cmark |
| --- | ---: | ---: | ---: | ---: |
| Original ten | 10/10 | 10/10 | 8/8 | 10/10 |
| Independent documents | 29/29 | 29/29 | 10/17 | 18/24 |
| All inputs | 39/39 | 39/39 | 18/25 | 28/34 |

Each denominator includes only documents where both programs produced cmark's exact bytes. On the six real documents, the score against cmark was **6/6**. The [complete report](benchmarks/) includes all 40 files, differing outputs, a second Linux host and memory use.

### Independent documents

Median milliseconds per invocation, including startup. **Bold** marks the lowest median with byte-identical HTML. † marks different output, excluded from the win counts.

| Document | Bytes | rxmd 0.1.4 | cmark 0.31.2 | cmark-gfm | MD4C 0.6.0 | pulldown-cmark |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Awesome README | 78,330 | **0.809** | 1.384 | 1.551 | 1.058† | 1.249 |
| CommonMark spec | 205,025 | **2.396** | 2.754 | 2.925 | 1.776† | 1.885† |
| Node.js README | 44,010 | 1.322 | 1.463 | 1.591 | 1.012† | **1.251** |
| pandas README | 3,045 | **0.433** | 0.548 | 0.642 | 0.548 | 0.700 |
| React changelog | 293,193 | **3.440** | 4.329 | 4.543 | 2.401† | 2.930† |
| Rust README | 3,304 | **0.461** | 0.554 | 0.653 | 0.554† | 0.704 |

![Median time and ratio to cmark for every independent document.](benchmarks/charts/independent.png)

On the 8,050,073-byte technical document, rxmd took **83.390 ms** and cmark took **109.254 ms**. Pulldown-cmark was faster at **59.990 ms** with identical HTML. MD4C took 56.670 ms with different output. On repeated `*a_ `, increasing the input from 20,000 to 160,000 repetitions changed rxmd's median from **0.901 to 4.248 ms**. See [scaling and depth](benchmarks/#scaling-and-depth).

### Original workloads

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

![Median times for rxmd and cmark on the ten original documents](benchmarks/charts/cmark.png)

### Python, JavaScript and PHP

On the 1 MiB guide, rxmd took **3.710 ms**. Python-Markdown took **215.6×** as long, markdown-it **113.4×** and PHP League CommonMark **148.6×**. Each invocation starts an interpreter, imports the library and converts one file. Reusing a process can change the ratios.

Cells show milliseconds and the ratio to rxmd. ⁎ indicates a missing final newline. † marks other differences. Neither counts towards byte-identical wins.

| Document | rxmd 0.1.4 | Python-Markdown | markdown-it | PHP League CommonMark |
| --- | ---: | ---: | ---: | ---: |
| Guide 128 KiB | 0.831 | 125.238⁎ (150.7×) | 175.709 (211.4×) | 101.672 (122.3×) |
| Guide 1 MiB | 3.710 | 799.727⁎ (215.6×) | 420.808 (113.4×) | 551.452 (148.6×) |
| README 1 MiB | 2.805 | 548.989† (195.7×) | 385.658 (137.5×) | 225.393† (80.4×) |
| Text 1 MiB | 1.253 | 200.462⁎ (160.0×) | 108.562 (86.6×) | 41.194 (32.9×) |
| Text 4 MiB | 3.667 | 678.412⁎ (185.0×) | 196.131 (53.5×) | 132.727 (36.2×) |
| Text 10 MiB | 11.661 | 1774.033⁎ (152.1×) | 302.425 (25.9×) | 296.707 (25.4×) |
| Manual 182 KiB | 1.285 | 139.382† (108.5×) | 124.852 (97.2×) | 87.246† (67.9×) |
| Varied 1 MiB | 3.514 | 921.890⁎ (262.3×) | 399.356 (113.6×) | 525.932 (149.7×) |
| Nested 1 MiB | 7.174 | 2455.936⁎ (342.3×) | 750.523 (104.6×) | 1416.146† (197.4×) |
| Images 1 MiB | 5.904 | 3018.937† (511.3×) | 606.177 (102.7×) | 1064.424 (180.3×) |

[Commands, versions and raw samples](benchmarks/) · [Independent corpus](benchmarks/independent/)

## Use the library

Install [Rattlex v0.0.1](https://github.com/chigwell/rattlex#install-a-release) on x86-64 Linux with AVX2. In an existing [rpack](https://github.com/chigwell/rpack) project, add the parser and renderer.

```sh
rpack add rattlex_markdown --git https://github.com/chigwell/rattlex-markdown.git --version '^0.1.4'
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

The parser can render ordinary paragraphs, headings, nested tight lists, explicit quotes
and fenced code directly. The block parser handles other containers and
reference definitions. Only ambiguous inline content needs the full
tokenizer. Image descriptions use escaped text, even for nested markup.
The sink buffers output privately until EOF, so a retry cannot duplicate a
prefix on stdout. GFM and extensions use the tree. Use `finish()` to obtain
editable nodes and source positions.

On buffered input the block parser borrows line slices. Delimiter matching
remembers the lower bound of a failed search for each closer class within
a link or image scope. This avoids repeatedly scanning the same openers on
inputs such as repeated `*a_ `. Backtick matching indexes remaining run
widths after its first miss.

## Limits and extensions

The default input limit is 512 MiB, with a threshold of 8 MiB for switching to a private, immediately unlinked temporary file. The parser validates incoming chunks, then resolves blocks and inline syntax at EOF. Lines, references and tree nodes still need memory proportional to the document. Adjust `max_bytes`, `spool_threshold`, `max_nodes` (2 million by default) and `max_depth` (128 by default, block recursion capped at 256). A single line of adjacent block quote markers can be processed iteratively with an explicit higher depth limit. The default still rejects 5,000 nested quotes. These are logical limits. They cannot guarantee a specific peak RSS.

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
