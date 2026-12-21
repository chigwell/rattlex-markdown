# Independent Markdown corpus

Run this from the repository root with Python 3.12 and curl.

```sh
python3 benchmarks/independent/prepare.py target/independent
```

Use a new or empty directory. The script verifies the 30 original filenames
and SHA-256 digests in [SHA256SUMS](SHA256SUMS) before publishing any files.
Run the same command again to verify the directory offline. Missing, extra
or modified files cause an error and the directory is left untouched.

These 30 inputs supplement the ten existing benchmark workloads.

* Six `real_*` documents come from the
  [Awesome](https://github.com/sindresorhus/awesome/blob/bc98e517ddca672f55f9857d714fc3ea3c3540b2/readme.md),
  [Node.js](https://github.com/nodejs/node/blob/6be178e8d960bfc556d6737b005f1ce6ed0448ee/README.md),
  [pandas](https://github.com/pandas-dev/pandas/blob/e90795ff0e9a648ffd1eb23385cea9749b0ea19d/README.md)
  and [Rust](https://github.com/rust-lang/rust/blob/f0f849d96ff7c1ea57eca1de63a966e8f832baf5/README.md)
  READMEs, the [React changelog](https://github.com/facebook/react/blob/e8738f0c628b4c321c5ce8077390ba48a8208341/CHANGELOG.md)
  and the [CommonMark 0.31.2 specification](https://github.com/commonmark/commonmark-spec/blob/9103e341a973013013bb1a80e13567007c5cef6f/spec.txt).
  [prepare.py](prepare.py) fetches each file from a pinned upstream commit.
* Fourteen `syn_*` files reproduce the independent evaluation's generated
  documents, with seed `20261221`. They cover mixed markup, nested blocks,
  links, images, Unicode, plain text, line endings and empty input. Size
  suffixes are the original labels. Use actual file lengths for throughput.
* Ten `path_*` files exercise long delimiter runs, open links and comments,
  entities, reference definitions and 5,000 nested block quotes. The mixed
  emphasis case contains 20,000 repetitions of `*a_ ` followed by a newline.

Check exit status and compare the output bytes with cmark before timing.
Report errors and differing output separately from byte-identical wins.
