# Verification of Rattlex Markdown 0.1.4

The [CLI workflow](https://github.com/chigwell/rattlex-markdown-cli/actions/workflows/ci.yml) builds the runtime executable and a separate `//:rxmd.proved` binary with AnTT contract checks. The latter target includes JSON export only. Its current contracts permit I/O. A successful build does not establish equivalence with the entire grammar.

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

See the [locked dependencies](https://github.com/chigwell/rattlex-markdown-cli/blob/v0.1.4/rattle.lock) and [JSON verification notes](https://github.com/chigwell/rattle-json/blob/main/docs/VERIFICATION.md). A round-trip proof for the AST remains open.

## Runtime checks

- [Parser CI](https://github.com/chigwell/rattlex-markdown/actions/workflows/ci.yml) compares all 652 HTML fragments, validates trees and checks that byte-at-a-time, seeded partitions and every single split up to 32 bytes preserve the same AST in both storage modes. It also compares event output with tree rendering in trusted and safe modes. Event checks cover nested image descriptions, URI policy, partial spool buffers, limits and fallback. The GFM subset has its own checks.
- [CLI CI](https://github.com/chigwell/rattlex-markdown-cli/actions/workflows/ci.yml) checks all 652 examples with both executables and compares their JSON trees byte for byte. The checker rejects a missing file, an extra space and a newline added to the empty example. Additional tests exercise invalid UTF-8, output collisions, temporary-file failures and stdout write errors.
- [Structural regressions](tests/stress.rt) cover short nodes, late definitions, unmatched brackets, long emphasis runs and a large paragraph. [Measurements](benchmarks/) describe a separate set of workloads. None of these samples bounds worst-case memory or time.

## Stable release requirements

Before claiming a verified release, discharge the open obligations above for
the exact locked dependency graph and build the linked binary with proofs
enabled. Review the generated verdict and its axioms, the specifications,
all proof exclusions and the [Rattlex trust assumptions](https://github.com/chigwell/rattlex/blob/v0.0.1/rattlex/docs/THREAT_MODEL.md).
Test resource exhaustion, stalled I/O and external filesystem failures
separately. These can still interrupt a formally checked program.
