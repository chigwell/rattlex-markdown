# Markdown CLI benchmarks

## Mixed markup improvements on main

[Run 50841449565](https://github.com/chigwell/rattlex-markdown/actions/runs/50841449565)
compared the [0adab95 runtime archive](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50839196617)
with the published 0.1.0 archive and cmark 0.31.2 on the same AMD EPYC 9V74 runner.
The [workflow](https://github.com/chigwell/rattlex-markdown/blob/073652e0395afa648d39846de88c56a206909a36/.github/workflows/benchmark.yml)
pins the earlier README and release hashes. The container had a one-CPU quota
and 4 GiB of memory. Each entry is the median of 11 fresh processes, including
startup and I/O, with rotating launch order and 1 ms timer resolution. The
separate AnTT build was checked for output parity and excluded from timing.

| Input | 0.1.0 ms | 0adab95 ms | cmark ms | 0adab95 MiB/s | cmark MiB/s | 0adab95 peak KiB | cmark peak KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Guide 128 KiB | 4 | 4 | 3 | 31.3 | 41.7 | 4,896 | 3,196 |
| Guide 1 MiB | 29 | 25 | 21 | 40.0 | 47.6 | 26,264 | 15,348 |
| Repeated README 1 MiB | 16 | 13 | 10 | 76.9 | 100.0 | 13,212 | 6,764 |
| Text 1 MiB | 3 | 3 | 4 | 333.3 | 250.0 | 3,872 | 3,996 |
| Text 4 MiB | 8 | 8 | 15 | 500.0 | 266.7 | 12,544 | 12,408 |
| Text 10 MiB | 23 | 23 | 38 | 434.8 | 263.2 | 35,588 | 28,404 |

The three programs agreed byte for byte on every input above. The parser
now splits LF-only input in memory without accumulating each byte of each
line. It tracks unmatched delimiters by count and avoids extra copies of
simple URLs and inline code. The renderer emits runs of leaf nodes directly.
The 1 MiB README took 18.75% less time and the 1 MiB guide took 13.8% less.
The plaintext medians were unchanged. The guide and README still cost
more time and peak memory than cmark. Compare within a run because the
processor and load can change.

The [stress run](results/0adab95/stress.txt) matched cmark through 512 MiB,
using 1,325,732 KiB peak RSS and a 512 MiB logical spool for the largest
document. See the [full report](results/0adab95/report.md),
[raw timings](results/0adab95/results.txt), [host and versions](results/0adab95/environment.txt)
and [runtime archive checksum](results/0adab95/SHA256SUMS).
Only rows marked `exact` are comparable. While the artifact is available,
use the following command to repeat the run.

```sh
gh workflow run benchmark.yml -R chigwell/rattlex-markdown --ref main -f run=50839196617
```

## rxmd 0.1.0 on native Linux x86-64

The [release measurement](https://github.com/chigwell/rattlex-markdown/actions/runs/50829866578) used the [published archive](https://github.com/chigwell/rattlex-markdown-cli/releases/tag/v0.1.0) on an Intel Xeon 6975P-C. Its [SHA-256](results/v0.1.0/SHA256SUMS) matches the archive from [CLI CI](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50828787935). Docker limited the job to one CPU and 4 GiB of memory. The output check saved a complete copy and compared it against cmark 0.31.2. After that check, eleven fresh processes per engine and workload read stdin and wrote to `/dev/null` with a rotating starting order. Medians include startup. The timer resolution was 1 ms.

| Input | rxmd ms | cmark ms | rxmd MiB/s | cmark MiB/s | rxmd peak KiB | cmark peak KiB | rxmd spool MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Guide 128 KiB | 4 | 3 | 31.3 | 41.7 | 5,028 | 3,084 | 0 |
| Guide 1 MiB | 23 | 17 | 43.5 | 58.8 | 26,452 | 15,220 | 0 |
| Repeated README 1 MiB | 13 | 8 | 76.9 | 125.0 | 13,552 | 6,904 | 0 |
| Text 1 MiB | 2 | 3 | 500.0 | 333.3 | 3,876 | 4,088 | 0 |
| Text 4 MiB | 6 | 10 | 666.7 | 400.0 | 12,552 | 12,188 | 0 |
| Text 10 MiB | 21 | 27 | 476.2 | 370.4 | 35,592 | 28,256 | 10 |

The prose scanner handles one-line ASCII paragraphs separated by blank lines. A possible Markdown construct falls back to the full parser. A document over 8 MiB uses a private spool equal to its input length. The table shows logical file sizes. Physical disk traffic depends on the filesystem and page cache. Every rxmd output matched. The README case repeats the [actual project README at the tested revision](https://github.com/chigwell/rattlex-markdown/blob/81fed77fa84c6ae8b98ebbea83802bd45b06e5c9/README.md), padding the remainder with blank lines. The guide mixes headings, links, code, emphasis and Unicode.

- See the [Rattlex-generated report](results/v0.1.0/report.md), [individual measurements](results/v0.1.0/results.txt) and [machine and package versions](results/v0.1.0/environment.txt). The raw report includes three nonmatching results for diagnostics. Python-Markdown omitted the final LF twice, and MD4C differed on the README. Exclude those rows from speed comparisons.
- The [stress log](results/v0.1.0/stress.txt) records KiB, elapsed seconds including file output, maximum RSS in KiB and byte comparison. All six sizes matched. At the 512 MiB default input cap, one pass used 1,325,516 KiB and took 1.18 s. This test does not establish a bound for documents with denser markup.
- A [previous run](https://github.com/chigwell/rattlex-markdown/actions/runs/50829197508) used the same inputs, a different AMD host and the older spooling code. See [report](results/pre-spool/report.md) and [samples](results/pre-spool/results.txt). Hardware differences preclude attributing the entire change to the scanner.

The [workflow at the tested revision](https://github.com/chigwell/rattlex-markdown/blob/81fed77fa84c6ae8b98ebbea83802bd45b06e5c9/.github/workflows/benchmark.yml) contains all commands. The [comparison image](Dockerfile) builds the pinned upstream cmark and MD4C sources in Release mode. The reference uses `cmark-0312 --unsafe`, rxmd uses `--unsafe` and MD4C uses `--commonmark --xhtml`. Extensions are off. To repeat on main while the build artifact is available, use the following command. The current workflow pins the README bytes above, checks the release archive checksum and times 0.1.0 alongside the selected build on the same runner.

```sh
gh workflow run benchmark.yml -R chigwell/rattlex-markdown --ref main -f run=50828787935
```

## In-memory SIMD scan

[Run 50826610023](https://github.com/chigwell/rattlex-markdown/actions/runs/50826610023) used an [rxmd build with the vectorized prose scanner](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50826329789) on an AMD EPYC 7763 with a single CPU quota and 4 GiB of memory. Here are the medians over five launches and peak RSS on the untimed output checks. Every rxmd byte matched cmark 0.30.2 on these workloads.

| Document | rxmd ms | cmark ms | rxmd MiB/s | cmark MiB/s | rxmd KiB RSS | cmark KiB RSS | rxmd spool MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Guide 128 KiB | 7 | 5 | 17.9 | 25.0 | 5,144 | 3,668 | 0 |
| Guide 1 MiB | 41 | 30 | 24.4 | 33.3 | 30,324 | 16,944 | 0 |
| Text 1 MiB | 4 | 6 | 250.0 | 166.7 | 3,864 | 4,432 | 0 |
| Text 4 MiB | 10 | 20 | 400.0 | 200.0 | 12,536 | 12,500 | 0 |
| Text 10 MiB | 73 | 51 | 137.0 | 196.1 | 40,148 | 28,720 | 10 |

Spool size is the logical file length implied by the input and settings. Filesystem allocation and physical I/O depend on the host. The optimization targets simple ASCII paragraphs on individual lines. Mixed documents still use the general parser. The 10 MiB case used the general parser in this build.

See the [samples for seven CLIs](results/simd/results.txt), [package versions](results/simd/environment.txt) and [CLI archive checksum](results/simd/SHA256SUMS). Compare engines within one run. Machines, load and timing precision vary between runs.

## Earlier native Linux x86-64 baseline

[GitHub Actions run 50824066256](https://github.com/chigwell/rattlex-markdown/actions/runs/50824066256)
used the [CLI artifact from run 50823650762](https://github.com/chigwell/rattlex-markdown-cli/actions/runs/50823650762)
on an AMD EPYC 9V74 virtual machine. The comparison container had a one-CPU
quota and a 4 GiB memory limit.

The 128 KiB guide contains headings, links, emphasis, code and multilingual text.
The 1 MiB document has 1,024 plain paragraphs. Each case repeats a deterministic
1 KiB block. The comparison uses five separate processes per engine and input,
after one untimed output check. Times are medians. RSS is the peak from the
output check, measured by GNU time in KiB.

| CLI | Guide, ms | Guide, KiB RSS | Text, ms | Text, KiB RSS | Output vs cmark |
| --- | ---: | ---: | ---: | ---: | --- |
| rxmd | 5 | 5,128 | 8 | 6,280 | Exact |
| cmark | 4 | 3,704 | 5 | 4,512 | Exact |
| cmark-gfm | 4 | 5,124 | 5 | 4,756 | Exact |
| pulldown-cmark | 2 | 3,472 | 4 | 5,380 | Exact |
| markdown-it | 213 | 70,792 | 139 | 62,580 | Exact |
| league/commonmark | 122 | 26,140 | 53 | 27,536 | Exact |
| Python-Markdown | 140 | 23,180 | 247 | 24,780 | Missing final LF |

The [raw samples](results/native/results.txt) record elapsed seconds to the
nearest millisecond. A difference of 1 ms is at the resolution of this test.
See [processor and packages](results/native/environment.txt) and the
[archive checksum](results/native/SHA256SUMS). To rerun while the artifact is
available, use the following command. Later runs may need a fresh CLI build ID.

```sh
gh workflow run benchmark.yml -R chigwell/rattlex-markdown --ref main -f run=50823650762
```

## Emulated Linux x86-64

The same inputs were measured on a shared arm64 computer running Linux
amd64 containers under emulation, with one CPU and 1 GiB of memory.
The host also ran compiler checks. Keep this series separate from the native run.

| CLI | Guide, ms | Guide, KiB RSS | Text, ms | Text, KiB RSS | Output vs cmark |
| --- | ---: | ---: | ---: | ---: | --- |
| rxmd | 106 | 17,144 | 248 | 17,868 | Exact |
| cmark | 57 | 6,584 | 52 | 7,476 | Exact |
| cmark-gfm | 53 | 7,956 | 94 | 8,308 | Exact |
| pulldown-cmark | 47 | 6,600 | 116 | 8,564 | Exact |
| markdown-it | 1,187 | 87,380 | 1,640 | 83,468 | Exact |
| league/commonmark | 401 | 36,012 | 438 | 38,124 | Exact |
| Python-Markdown | 594 | 32,308 | 1,202 | 33,464 | Missing final LF |

On these inputs rxmd took longer than the three C and Rust tools and less
time than the Node.js and PHP tools. Python-Markdown is shown separately
because it omitted the last newline on both inputs. Byte equivalence on two
documents does not establish CommonMark conformance. The synthetic inputs
exclude raw HTML, dialect extensions and unsafe links.

[Raw samples](results/reduced-space.txt) and [environment](results/environment.txt)
record the five times in seconds, the tool versions, the binary checksums and
the container limits. The time spread was large. For example, the 1 MiB rxmd
runs ranged from 146 to 828 ms. These samples do not establish a throughput
ranking for libraries inside a long-running process.

## Rattlex memory settings

The main run sets `--table-space 8388608` for generic type metadata instead of
the compiler default of 256 MiB. An [earlier development run](results/default-space.txt)
with the default setting used 269,576 KiB RSS on the guide. Even `rxmd --version`
used 265,212 KiB with the default and 11,448 KiB with the smaller setting.
The development snapshots and background load differed between runs.
Check the complete test suite whenever changing this limit.

## Reproduce the comparison

Start in this directory with a Linux x86-64 rxmd build. The measured binaries
used the Rattlex v0.0.1 compiler with `--unproved -O3 --whole-program`.
Use `--table-space 8388608` for the main run. The benchmark helper in
[bench.rt](bench.rt) generates input, classifies output without normalization,
calculates medians and reports throughput. Bash launches the existing CLIs
because this Rattlex release has no child-process API.

```sh
mkdir -p ../target/bench
cp /path/to/rxmd ../target/bench/rxmd-8m
cp bench.rt ../target/bench/
docker run --rm --network none --platform linux/amd64 \
  -v "$PWD/../target/bench:/work" -w /work rattlex/rattlex:v0.0.1 build bench.rt
docker build --platform linux/amd64 -t rxmd-bench:bookworm .
docker run --rm -it --network none --platform linux/amd64 --cpus 1 --memory 1g \
  -v "$PWD/../target/bench:/bench" rxmd-bench:bookworm bash
```

Inside the container, check package versions against the recorded environment.
The Debian base image is pinned, but Debian repositories may have updated
packages. Only run `--unsafe` with the generated trusted inputs.

```bash
(
set -eu
export LC_ALL=C.UTF-8
export TIMEFORMAT=%3R
cd /tmp
command_for() {
    case "$1" in
      rxmd) cmd=(/bench/rxmd-8m --unsafe) ;;
      cmark) cmd=(cmark --unsafe) ;;
      cmark-gfm) cmd=(cmark-gfm --unsafe) ;;
      pulldown-cmark) cmd=(pulldown-cmark) ;;
      Python-Markdown) cmd=(markdown_py) ;;
      markdown-it) cmd=(node -e "process.stdout.write(require('markdown-it')('commonmark').render(require('fs').readFileSync(0,'utf8')))") ;;
      league-commonmark) cmd=(php -r 'require "/usr/share/php/League/CommonMark/autoload.php"; echo (new League\CommonMark\CommonMarkConverter())->convert(stream_get_contents(STDIN));') ;;
    esac
}
engines=(rxmd cmark cmark-gfm pulldown-cmark Python-Markdown markdown-it league-commonmark)
measure() {
    /bench/bench make "$1" "$2" input.md
    cmark --unsafe < input.md > reference
    for engine in "${engines[@]}"; do
        command_for "$engine"
        /usr/bin/time -f %M -o "$engine.rss" "${cmd[@]}" < input.md > output
        /bench/bench classify reference output > "$engine.check"
        echo "$1 $2 $engine $(cat "$engine.check")" >&2
        : > "$engine.times"
    done
    for pass in 1 2 3 4 5; do
        for engine in "${engines[@]}"; do
            command_for "$engine"
            { time "${cmd[@]}" < input.md > /dev/null; } 2>> "$engine.times"
        done
    done
    for engine in "${engines[@]}"; do
        echo "$1 $2 $engine" $(cat "$engine.check" "$engine.rss" "$engine.times")
    done
}
measure guide 128
measure text 1024
) > /bench/results.txt
/bench/bench report /bench/results.txt
```

Each line contains the input profile, KiB, engine, comparison status, peak
RSS in KiB and elapsed seconds for each fresh process. Compare the rows with
status `exact` together. Investigate a `different` result before comparing times.
The comparison step writes the full output to a temporary file. Timed runs
write to `/dev/null`. No rendering options are enabled for extensions.

## Larger inputs

The separate stress check compares all output bytes with cmark on the plain
text profile. It passes through the default spool threshold and includes the
time to write the entire HTML output to disk. Each size runs once.

```bash
(
set -eu
cd /tmp
for size in 1024 10240 102400 204800; do
    /bench/bench make text "$size" input.md
    cmark --unsafe < input.md > reference
    /usr/bin/time -f "$size %e %M" -o rss /bench/rxmd-8m --unsafe < input.md > actual
    echo $(cat rss) $(/bench/bench classify reference actual)
done
) > /bench/stress.txt
```

The [stress log](results/stress.txt) records input size in KiB, elapsed seconds,
peak RSS in KiB and the comparison status. All four sizes (1, 10, 100 and
200 MiB) matched cmark. At 200 MiB peak RSS reached **635,044 KiB**. We
stopped before 400 MiB because another doubling at the observed memory
growth could exceed the 1 GiB container limit. This is the largest size
tested for this workload. A document with many more AST nodes may hit
a resource limit earlier.

## In-process Rattlex measurements

[The warm benchmark](warm.rt) keeps the input in memory and constructs a new
tree and output string for each pass. It checks the complete output against
cmark on three warm-up iterations and once after measurement. It times 31
conversions including destruction of the tree and output. File I/O, CLI startup
and byte comparisons are outside the timed region.

| Input | Median | p95 |
| --- | ---: | ---: |
| 128 KiB guide | 7.561 ms | 30.721 ms |
| 1 MiB text | 8.725 ms | 20.467 ms |

These [raw samples](results/warm.txt) were collected on the **emulated** host.
The p95 is the 30th smallest of 31 measurements. Do not compare the in-process
figures against the CLI table. To repeat from the integration directory, use
the helper built above and a local cmark installation.

```sh
cd ../integration
bazel build //:warm
../target/bench/bench make guide 128 ../target/bench/guide.md
../target/bench/bench make text 1024 ../target/bench/text.md
for input in ../target/bench/guide.md ../target/bench/text.md; do
    cmark --unsafe < "$input" > ../target/bench/reference.html
    ./bazel-bin/warm "$input" ../target/bench/reference.html
done
```

## Limits of upstream benchmark runners

The [goldmark benchmark](https://github.com/yuin/goldmark/blob/f882e9566eae7e6a4919d028eefe8a1c676d626f/_benchmark/cmark/goldmark_benchmark.go)
accepts an input file, parses it repeatedly and reports average time. Its
HTML buffer stays private, so the test cannot check the output bytes.
The [commonmark-java JMH suite](https://github.com/commonmark/commonmark-java/blob/5f0760f6c85f8c5e80245d66069cdb4bed5df7ce/commonmark/src/test/java/org/commonmark/test/SpecBenchmark.java)
uses bundled specification examples and reports the length of rendered text.
Neither program supplies a comparable CLI or a verifiable in-process result
for the two documents above. We omitted those engines from the rankings.

## C++ file conversion

We built the unmodified [md4qt 4.0.0 converter](https://github.com/KDE/md4qt/blob/f4beb3f882cd80ec20091cabe8aef3607bcded42/md2html/main.cpp)
with GCC 12.2 and Qt 6.4.2 and ran it on the same emulated host.
The converter requires input and output paths. It emits a full HTML document
with an article wrapper and file-path anchors. The rxmd fragments matched
cmark, while md4qt produced different bytes on both inputs. We excluded these
runs from the CLI speed table.

| Input | cmark and rxmd bytes | md4qt bytes |
| --- | ---: | ---: |
| Guide, 128 KiB | 169,344 | 179,331 |
| Text, 1 MiB | 1,054,720 | 1,055,874 |

The [diagnostic log](results/md4qt.txt) shows both comparison statuses, byte
counts and the first 144 bytes of the md4qt output. Its last ten numbers per
input alternate rxmd and md4qt file-to-file elapsed seconds under load.
These numbers cannot support a like-for-like comparison.

```sh
docker build --platform linux/amd64 -f Dockerfile.md4qt -t rxmd-bench:md4qt .
docker run --rm -it --network none --platform linux/amd64 --cpus 1 --memory 1g \
  -v "$PWD/../target/bench:/bench" rxmd-bench:md4qt bash
```

Inside the comparison container, run the following commands.

```bash
set -eu
cd /tmp
export TIMEFORMAT=%3R
/bench/bench make guide 128 guide.md
/bench/bench make text 1024 text.md
for input in guide.md text.md; do
    cmark --unsafe < "$input" > ref.html
    /bench/rxmd-8m --unsafe -o rxmd.html "$input"
    md2html -m "$input" -o qt.html
    echo "$input"
    /bench/bench classify ref.html rxmd.html
    /bench/bench classify ref.html qt.html
    wc -c ref.html rxmd.html qt.html
    head -c 144 qt.html
    echo
    for pass in 1 2 3 4 5; do
        { time /bench/rxmd-8m --unsafe -o rxmd.html "$input"; } 2>&1
        { time md2html -m "$input" -o qt.html; } 2>&1
    done
done
```
