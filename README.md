# rattlex-markdown

Parse UTF-8 Markdown into an editable [document tree](https://github.com/chigwell/rattlex-markdown-ast) in Rattlex. Use [rxmd](https://github.com/chigwell/rattlex-markdown-cli) to convert files or stdin to HTML and versioned JSON.

**CommonMark 0.31.2 — 652/652 examples** in [library CI](https://github.com/chigwell/rattlex-markdown/actions/runs/50828461227) and [CLI CI](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50828787935). The [integration suite](integration/main.rt) compares the exact UTF-8 bytes of each HTML fragment in trusted-input mode. This 0.x runtime preview has partial [formal verification](VERIFICATION.md).

[Download rxmd for Linux x86-64 with AVX2](https://github.com/chigwell/rattlex-markdown-cli/releases/tag/v0.1.0) or install the libraries below. The CLI defaults to escaped HTML and filtered links. Use `--unsafe` only with trusted Markdown.

## Use the library

Install [Rattlex v0.0.1](https://github.com/chigwell/rattlex#install-a-release) on x86-64 Linux with AVX2. In an existing [rpack](https://github.com/chigwell/rpack) project, add the parser and renderer.

```sh
rpack add rattlex_markdown --git https://github.com/chigwell/rattlex-markdown.git --version '^0.1.1'
rpack add rattlex_markdown_html --git https://github.com/chigwell/rattlex-markdown-html.git --version '^0.1.1'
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

## Native CLI performance

The [development build at 0adab95](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50839196617)
reduced median conversion time by **19% on the README** and **14% on the guide**
relative to 0.1.0. Both rxmd builds beat cmark on the plain text inputs.
cmark still finished first among these three on the two markup-heavy inputs.

| Input | rxmd 0.1.0 | rxmd 0adab95 | cmark 0.31.2 |
| --- | ---: | ---: | ---: |
| Repeated README, 1 MiB | 16 ms | 13 ms | 10 ms |
| Mixed guide, 1 MiB | 29 ms | 25 ms | 21 ms |
| Plain text, 4 MiB | 8 ms | 8 ms | 15 ms |
| Plain text, 10 MiB | 23 ms | 23 ms | 38 ms |

[Run 50841449565](https://github.com/chigwell/rattlex-markdown/actions/runs/50841449565)
used one AMD EPYC 9V74 runner. Each median covers 11 fresh processes. All three
CLIs produced byte-identical HTML. See [all six inputs and raw measurements](benchmarks/).
The runtime binary and the separately checked binary share a source revision.
Only the runtime binary was timed.

### Original release measurement on Intel

The [rxmd 0.1.0 Linux archive](https://github.com/chigwell/rattlex-markdown-cli/releases/tag/v0.1.0) rendered 4 MiB of simple ASCII paragraphs in **6 ms** against **10 ms** for cmark 0.31.2. The 10 MiB input went through a temporary file and finished in **21 ms** against **27 ms**. On the 1 MiB README workload, cmark finished in **8 ms** and rxmd in **13 ms**. The two programs emitted identical HTML on all six inputs.

[GitHub Actions run 50829866578](https://github.com/chigwell/rattlex-markdown/actions/runs/50829866578) used an Intel Xeon 6975P-C runner with a one-CPU quota and 4 GiB of memory. Each median includes process startup, stdin, parsing, rendering and stdout. Eleven processes ran per input with rotated order and a 1 ms clock resolution. Only byte-identical conversions are shown.

| CLI | Guide 128 KiB | Guide 1 MiB | README 1 MiB | Text 1 MiB | Text 4 MiB | Text 10 MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| rxmd 0.1.0 | 4 ms | 23 ms | 13 ms | 2 ms | 6 ms | 21 ms |
| cmark 0.31.2 | 3 ms | 17 ms | 8 ms | 3 ms | 10 ms | 27 ms |
| cmark 0.30.2 | 3 ms | 18 ms | 8 ms | 3 ms | 11 ms | 28 ms |
| cmark-gfm | 3 ms | 20 ms | 8 ms | 3 ms | 11 ms | 28 ms |
| MD4C 0.6.0 | 1 ms | 6 ms | different | 2 ms | 8 ms | 19 ms |
| pulldown-cmark | 2 ms | 9 ms | 5 ms | 3 ms | 7 ms | 17 ms |
| markdown-it | 181 ms | — | — | 115 ms | — | — |
| league/commonmark | 110 ms | — | — | 59 ms | — | — |

The dashes indicate unmeasured combinations. Python-Markdown took 131 ms for the 128 KiB guide and 205 ms for 1 MiB of text. Both outputs omitted a final newline. MD4C produced different README bytes.

The largest stress case matched cmark on **512 MiB** of prose, the default input limit, with **1,325,516 KiB** peak RSS. See [versions, throughput, memory, raw samples and reproduction instructions](benchmarks/).

## Extension coverage

The [extension runner](integration/gfm.rt) checks 24 HTML outputs and one crash-only case from [cmark-gfm's extension suite](https://github.com/github/cmark-gfm/blob/7fe8904ee31fa24b772ae565c4908b1394850de6/test/extensions.txt) by Yuki Izumi (CC BY-SA 4.0). It covers tables, strikethrough, autolinks, tag filtering and task lists. The separate footnote and interoperability sections use a different extension profile and are outside this count.

## Development checks

On main, `bazel build --jobs=1 //:rattlex_markdown.proved` checks the parser
with proof-enabled tree, Unicode and entity dependencies. This selection
excludes the JSON importer, which the parser never calls. The source parser
is identical to the runtime target. The Rust dialect of Rattlex has permissive
default I/O contracts. This check alone cannot establish the grammar,
termination or stream equivalence properties in [the verification notes](VERIFICATION.md).
