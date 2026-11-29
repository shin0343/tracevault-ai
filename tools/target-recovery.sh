#!/bin/sh
# Run on the QNX target from the directory containing the release binaries.
set -eu
[ "$(uname -s)" = QNX ]
work=$(mktemp -d)
writer=
producer=
cleanup() {
    for child in "$writer" "$producer"; do
        [ -z "$child" ] || kill "$child" 2>/dev/null || true
    done
}
trap cleanup EXIT
mkfifo "$work/stream"
./archive capture "$work/interrupted.tv" 500000 4000 raw 0 0 1 1 1 1 1000 <"$work/stream" &
writer=$!
./workload 4000 77 normal capture >"$work/stream" 2>"$work/workload.log" &
producer=$!
tries=0
until [ -f "$work/interrupted.tv" ] && [ "$(wc -c <"$work/interrupted.tv")" -ge 1024 ]; do
    tries=$((tries + 1))
    test "$tries" -lt 40
    sleep 0.1
done
kill -KILL "$writer"
wait "$writer" 2>/dev/null || true
writer=
wait "$producer" 2>/dev/null || true
producer=
if ./archive inspect "$work/interrupted.tv" >"$work/verified.csv" 2>"$work/result.log"; then
    echo 'incomplete archive unexpectedly passed' >&2
    exit 1
fi
test "$(wc -l <"$work/verified.csv")" -gt 1
cat "$work/result.log"
printf 'Verified CSV lines including header: '
wc -l <"$work/verified.csv"
printf 'Interrupted file bytes: '
wc -c <"$work/interrupted.tv"
