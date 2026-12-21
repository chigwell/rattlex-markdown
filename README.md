# rattlex-markdown

Parse UTF-8 Markdown into an editable [document tree](https://github.com/chigwell/rattlex-markdown-ast) in Rattlex. Use [rxmd](https://github.com/chigwell/rattlex-markdown-cli) to convert files or stdin to HTML and versioned JSON.

**CommonMark 0.31.2 — 652/652 examples** in local runtime tests. The [integration suite](integration/main.rt) compares the exact UTF-8 bytes of each HTML fragment. This checks the published examples, not every possible input. This is an experimental 0.x build without a full proof.

## Use the library

Install [Rattlex v0.0.1](https://github.com/chigwell/rattlex#install-a-release) on x86-64 Linux with AVX2. In an existing [rpack](https://github.com/chigwell/rpack) project, add the parser and renderer.

```sh
rpack add rattlex_markdown --git https://github.com/chigwell/rattlex-markdown.git --version '^0.1.0'
rpack add rattlex_markdown_html --git https://github.com/chigwell/rattlex-markdown-html.git --version '^0.1.0'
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

For 4 MiB of plain ASCII paragraphs, rxmd took **10 ms** and cmark took **20 ms**. On the mixed 1 MiB guide, cmark finished in **30 ms** and rxmd took **41 ms**. Five fresh processes ran per input in a [Linux x86-64 comparison](https://github.com/chigwell/rattlex-markdown/actions/runs/50826610023) on one AMD EPYC 7763 CPU. Each median includes startup, stdin, parsing, rendering and stdout. The clock resolution was 1 ms.

| CLI | Mixed 128 KiB | Mixed 1 MiB | Text 1 MiB | Text 4 MiB | Text 10 MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| rxmd | 7 ms | 41 ms | 4 ms | 10 ms | 73 ms |
| cmark | 5 ms | 30 ms | 6 ms | 20 ms | 51 ms |
| cmark-gfm | 5 ms | 35 ms | 6 ms | 20 ms | 50 ms |
| pulldown-cmark | 3 ms | 15 ms | 5 ms | 13 ms | 29 ms |
| markdown-it | 303 ms | — | 186 ms | — | — |
| league/commonmark | 167 ms | — | 78 ms | — | — |
| Python-Markdown¹ | 201 ms | — | 313 ms | — | — |

¹ Python-Markdown omitted the final newline. The other measured outputs matched cmark. Dashes indicate unmeasured combinations. The [tested CLI](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50826329789) optimized in-memory prose. The 10 MiB case crossed its 8 MiB spill threshold. A separate stress run under emulation matched cmark on 200 MiB of prose using 635,044 KiB peak RSS. See [raw samples, versions, memory, throughput and reproduction instructions](benchmarks/).

## Extension coverage

The [extension runner](integration/gfm.rt) checks 24 HTML outputs and one crash-only case from [cmark-gfm's extension suite](https://github.com/github/cmark-gfm/blob/7fe8904ee31fa24b772ae565c4908b1394850de6/test/extensions.txt) by Yuki Izumi (CC BY-SA 4.0). It covers tables, strikethrough, autolinks, tag filtering and task lists. The separate footnote and interoperability sections use a different extension profile and are outside this count.
