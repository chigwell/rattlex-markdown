#!/usr/bin/env bash
# Run inside the comparison image with the prepared inputs mounted at /bench.
set -euo pipefail
export LC_ALL=C.UTF-8
cd /tmp

passes=21
stress=(1024 10240 102400 204800 409600 524288)
if [[ $# == 1 && $1 == --smoke ]]; then
    passes=1
    stress=(1024)
elif [[ $# != 0 ]]; then
    echo "Usage: bash /bench/measure.sh [--smoke]" >&2
    exit 2
fi

{
    dpkg-query -W cmark-gfm pulldown-cmark python3-markdown node-markdown-it php-league-commonmark
    python3 --version
    node --version
    php -r 'echo "PHP ", PHP_VERSION, PHP_EOL;'
    cmark-0312 --version
    md2html --version
    /bench/rxmd-candidate --version
    sha256sum /bench/rxmd-candidate
    echo "Timed passes: $passes"
} >> /bench/environment.txt 2>&1

: > /bench/inputs.txt
sample() {
    local kind=$1 input=$2 bytes kib digest engine rc match pass index start stop elapsed
    local -a cmd active=() times
    bytes=$(stat -c %s "$input")
    kib=$(( (bytes + 1023) / 1024 ))
    digest=$(sha256sum "$input")
    if [[ $kind != diagnostic_* ]]; then
        echo "$kind $kib $bytes ${digest%% *}" >> /bench/inputs.txt
    fi
    cmark-0312 --unsafe < "$input" > reference
    for engine in "${engines[@]}"; do
        command_for "$engine"
        rc=0
        /usr/bin/time -q -f %M -o "$engine.rss" "${cmd[@]}" < "$input" > output 2> diagnostic || rc=$?
        if (( rc != 0 )); then
            # Record only the documented refusal. A partial write, crash,
            # different error or failure on any other input is a test failure.
            if [[ $engine == rxmd && $kind == path_quotes_deep && $rc == 1 &&
                  ! -s output && $(<diagnostic) == 'rxmd: -: block depth limit' ]]; then
                echo "$kind $kib $engine depth-limit 0"
                echo "$kind $engine depth-limit (excluded)" >&2
                continue
            fi
            echo "$kind $engine failed with status $rc" >&2
            cat diagnostic >&2
            exit "$rc"
        fi
        match=$(/bench/bench classify reference output)
        echo "$kind $kib $engine $match" >&2
        if [[ $engine == rxmd && $match != exact ]]; then exit 1; fi
        echo "$match" > "$engine.check"
        : > "$engine.times"
        active+=("$engine")
    done
    for (( pass=1; pass<=passes; pass++ )); do
        for (( index=0; index<${#active[@]}; index++ )); do
            engine=${active[(index + pass) % ${#active[@]}]}
            command_for "$engine"
            # Sample Bash's microsecond clock without starting a timer process.
            start=$EPOCHREALTIME
            "${cmd[@]}" < "$input" > /dev/null
            stop=$EPOCHREALTIME
            elapsed=$(( ${stop/./} - ${start/./} ))
            test "$elapsed" -gt 0
            printf '%d.%06d\n' "$(( elapsed / 1000000 ))" "$(( elapsed % 1000000 ))" >> "$engine.times"
        done
    done
    for engine in "${active[@]}"; do
        mapfile -t times < "$engine.times"
        echo "$kind $kib $engine $(<"$engine.check") $(<"$engine.rss") ${times[*]}"
    done
}

measure() {
    /bench/bench make "$1" "$2" input.md
    sample "$1" input.md
}

{
    command_for() {
        case "$1" in
            rxmd)
                cmd=(/bench/rxmd-candidate --unsafe)
                if [[ ${kind:-} == diagnostic_quotes ]]; then cmd+=(--max-depth 5000); fi
                ;;
            cmark-0.31.2) cmd=(cmark-0312 --unsafe) ;;
            MD4C) cmd=(md2html --commonmark --xhtml) ;;
            cmark-gfm) cmd=(cmark-gfm --unsafe) ;;
            pulldown-cmark) cmd=(pulldown-cmark) ;;
            Python-Markdown) cmd=(markdown_py) ;;
            markdown-it) cmd=(node -e "process.stdout.write(require('markdown-it')('commonmark').render(require('fs').readFileSync(0,'utf8')))") ;;
            league-commonmark) cmd=(php -r 'require "/usr/share/php/League/CommonMark/autoload.php"; echo (new League\CommonMark\CommonMarkConverter())->convert(stream_get_contents(STDIN));') ;;
            *) echo "Unknown engine $1" >&2; exit 2 ;;
        esac
    }
    engines=(rxmd cmark-0.31.2 cmark-gfm MD4C pulldown-cmark Python-Markdown markdown-it league-commonmark)
    measure guide 128
    measure text 1024
    measure readme 1024
    measure guide 1024
    measure text 4096
    measure text 10240
    measure varied 1024
    measure nested 1024
    measure manual 182
    measure images 1024

    # Compare the five native programs on every additional document.
    engines=("${engines[@]:0:5}")
    independent=(/bench/independent/*.md)
    test "${#independent[@]}" -eq 30
    for input in "${independent[@]}"; do
        kind=${input##*/}
        sample "${kind%.md}" "$input"
    done
} > /bench/results.txt

# Diagnostics have their own samples. They are never additional wins
# in the main suite. Verify the source before scaling it.
python3 - <<'PYTHON'
from pathlib import Path
original = Path('/bench/independent/path_emph_mixed.md').read_bytes()
assert original == b'*a_ ' * 20000 + b'\n'
for repeats in [40000, 80000, 160000]:
    Path(f'{repeats}.md').write_bytes(b'*a_ ' * repeats + b'\n')
PYTHON
{
    engines=(rxmd cmark-0.31.2 MD4C)
    sample diagnostic_quotes /bench/independent/path_quotes_deep.md
    for repeats in 40000 80000 160000; do
        sample "diagnostic_emphasis_$repeats" "$repeats.md"
    done
} > /bench/diagnostics.txt

# The extra documents are unpadded. Preserve the KiB field in results.txt
# for compatibility, but calculate rates from exact byte counts.
python3 - "$passes" <<'PY' | tee /bench/report.md
from decimal import Decimal
from pathlib import Path
from statistics import median
import sys

root = Path('/bench')
sizes = {}
for line in (root / 'inputs.txt').read_text().splitlines():
    kind, kib, size, digest = line.split()
    sizes[kind, kib] = int(size)
assert len(sizes) == 40
seen = set()
print('| Input | KiB | Engine | vs cmark | Runs | Median ms | MiB/s | Peak KiB |')
print('| --- | ---: | --- | --- | ---: | ---: | ---: | ---: |')
for line in (root / 'results.txt').read_text().splitlines():
    kind, kib, engine, status, rss, *times = line.split()
    size = sizes[kind, kib]
    key = kind, kib, engine
    assert key not in seen, key
    seen.add(key)
    if status == 'depth-limit':
        assert kind == 'path_quotes_deep' and engine == 'rxmd' and not times
        print(f'| {kind} | {kib} | {engine} | {status} | 0 | — | — | — |')
        continue
    assert len(times) == int(sys.argv[1])
    seconds = median(map(Decimal, times))
    rate = size / (1024 * 1024 * seconds)
    print(f'| {kind} | {kib} | {engine} | {status} | {len(times)} | {seconds * 1000:.3f} | {rate:.1f} | {rss} |')
assert len(seen) == 230
print('\nInput KiB rounds up. Rates use exact byte counts from [inputs.txt](inputs.txt).')
PY

: > /bench/stress.txt
for size in "${stress[@]}"; do
    /bench/bench make text "$size" input.md
    cmark-0312 --unsafe < input.md > reference
    /usr/bin/time -f "$size %e %M" -o rss /bench/rxmd-candidate --unsafe < input.md > actual
    match=$(/bench/bench classify reference actual)
    echo "$(cat rss) $match" | tee -a /bench/stress.txt
    test "$match" = exact
done
