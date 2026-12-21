# rattlex-markdown

Parse UTF-8 Markdown into an editable [document tree](https://github.com/chigwell/rattlex-markdown-ast) in Rattlex. Use [rxmd](https://github.com/chigwell/rattlex-markdown-cli) to convert files or stdin to HTML and versioned JSON.

**CommonMark 0.31.2 — 652/652 examples** in [library CI](https://github.com/chigwell/rattlex-markdown/actions/workflows/ci.yml) and [CLI CI](https://github.com/chigwell/rattlex-markdown-cli/actions/workflows/ci.yml). The [integration suite](integration/main.rt) compares the exact UTF-8 bytes of each HTML fragment in trusted-input mode. This 0.x runtime preview has partial [formal verification](VERIFICATION.md).

[Download rxmd for Linux x86-64 with AVX2](https://github.com/chigwell/rattlex-markdown-cli/releases/tag/v0.1.4) or install the libraries below. The CLI defaults to escaped HTML and filtered links. Use `--unsafe` only with trusted Markdown.

## Run rxmd 0.1.4

```sh
rxmd README.md > README.html
rxmd --standalone --output index.html README.md
rxmd --ast README.md
```

[CLI options](https://github.com/chigwell/rattlex-markdown-cli#html-and-json) · [Benchmark method](benchmarks/)

## Performance

The [benchmark suite](benchmarks/) compares five native Markdown CLIs on
40 files. The [30 independent inputs](benchmarks/independent/) include six
real documents, mixed technical writing, code, Unicode and parser stress
cases. The original ten also run through Python-Markdown, markdown-it and
PHP League CommonMark. The [current report on main](https://github.com/chigwell/rattlex-markdown/tree/main/benchmarks)
lists medians, peak memory, output differences and exclusions.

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
