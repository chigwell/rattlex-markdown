# Markdown CLI benchmarks

These are early process-level measurements on a **shared arm64 computer running
linux/amd64 containers under emulation**. The host also ran compiler checks.
A native Linux run on dedicated hardware is still needed. This test includes
process startup, reading stdin, parsing, rendering and writing stdout.

## Results

The 128 KiB guide contains headings, links, emphasis, code and multilingual text.
The 1 MiB document has 1,024 plain paragraphs. Each case repeats a deterministic
1 KiB block. The comparison uses five separate processes per engine and input,
after one untimed output check. Times are medians. RSS is the peak from the
output check, measured by GNU time in KiB.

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
