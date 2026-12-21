# Verification of the Markdown toolchain

The 0.1.0 packages are runtime previews. The CLI build uses `proved = False`.
A green workflow means that the tests and the separate proof targets listed
below passed for that revision. It provides no theorem about the linked CLI.

## Linked development build

The optimized [CLI at 0adab95](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50839196617)
passed the same linked checks and all 652 HTML and JSON comparisons after
the parser and renderer changes. Its checked binary and runtime binary are
separate artifacts. See the [runtime measurements](benchmarks/).

[CLI run 50835304302](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50835304302)
checked and linked the separate `//:rxmd.proved` target at
[`7c14332`](https://github.com/chigwell/rattlex-markdown-cli/tree/7c143323aeef3898e9280de64428a400da9fd674).
The executable reproduced all 652 HTML outputs and matched the runtime
build's 652 JSON trees. Its dependency graph includes JSON export only.
The CLI never imports JSON. The linked check covers the current contracts,
including permissive I/O contracts. It does not establish the functional
properties below or cover subsequent changes. The 0.1.0 release archive
is unchanged.

## Checked functions and open work

Each `//verify:all` build checks an AnTT contract against a source module
shared with the runtime. Run `bazel build --lockfile_mode=error //verify:all`
from the corresponding checkout with the matching Rattlex v0.0.1 release
tree, AnTT and x86 model. Links refer to development branches.

| Package | Scope of the separate proof | Open proof obligations |
| --- | --- | --- |
| [Unicode](https://github.com/chigwell/rattlex-unicode/tree/main/verify) | ASCII whitespace and folding | UTF-8 validation across arbitrary chunks, table contents, range search and full folding |
| [Entities](https://github.com/chigwell/rattlex-html-entities/tree/main/verify) | Numeric scalar validity and substitution | Numeric accumulation, packed name lookup, contexts and rejection of malformed references |
| [Escaping](https://github.com/chigwell/rattlex-html-escape/tree/main/verify) | Replacement bytes, first match, bounds and skipped range | Appending unchanged slices, termination and the complete stream of escaped bytes |
| [URI](https://github.com/chigwell/rattlex-uri/tree/main/verify) | Hex digit encoding | Component splitting, percent processing and scheme filtering |
| [AST](https://github.com/chigwell/rattlex-markdown-ast/tree/main/verify) | Span checks, child index and traversal depth decisions on main | Traversal, cycles, tree edits, original offsets and lossless interchange |
| [Parser](verify) | Flanking and emphasis opener predicates, input length admission | Block and inline rules, termination, chunk and storage equivalence, SIMD fallback and all remaining limits |
| [HTML](https://github.com/chigwell/rattlex-markdown-html/tree/main/verify) | Escape selection, heading digit and destination selection given a policy decision | Whole traversal, context propagation, filtering, escaping and byte-level renderer semantics |
| [CLI](https://github.com/chigwell/rattlex-markdown-cli/tree/main/verify) | Resolving HTML and URI flags and rejecting incompatible outputs | Argument decoding, I/O errors, temporary storage, replacement semantics and the linked binary |

The CLI release [lock file](https://github.com/chigwell/rattlex-markdown-cli/blob/63c095041e245fa97087ac32f038e0341fef42f2/rattle.lock)
pins the AST at `d33a97f` and [rattle-json 0.2.0](https://github.com/chigwell/rattle-json/blob/v0.2.0/docs/VERIFICATION.md).
That AST predates the new traversal checks on its development branch.
The JSON dependency has an independent hexadecimal digit proof. Additional
[JSON helper contracts](https://github.com/chigwell/rattle-json/commit/d1ce12f)
are outside that lock. Serialization and deserialization need their own
round-trip argument.

## Runtime checks

- [Parser CI](https://github.com/chigwell/rattlex-markdown/actions/runs/50828461227) compares all 652 HTML fragments, validates trees and checks that byte-at-a-time, seeded partitions and every single split up to 32 bytes preserve the same AST in both storage modes. The GFM subset has its own checks.
- [CLI CI](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50828787935) invokes the executable 652 times. The checker rejects a missing file, an extra space and a newline added to the empty example. Additional tests exercise invalid UTF-8, output collisions, temporary-file failures and stdout write errors.
- [Structural regressions](tests/stress.rt) cover short nodes, late definitions, unmatched brackets, long emphasis runs and a large paragraph. [Measurements](benchmarks/) describe a separate set of workloads. None of these samples bounds worst-case memory or time.

## Stable release requirements

Before claiming a verified release, discharge the open obligations above for
the exact locked dependency graph and build the linked binary with proofs
enabled. Review the generated verdict and its axioms, the specifications,
all proof exclusions and the [Rattlex trust assumptions](https://github.com/chigwell/rattlex/blob/v0.0.1/rattlex/docs/THREAT_MODEL.md).
Test resource exhaustion, stalled I/O and external filesystem failures
separately. These can still interrupt a formally checked program.
