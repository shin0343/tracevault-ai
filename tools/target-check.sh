#!/bin/sh
# Run from the directory containing the cross-built binaries on the QNX target.
set -eu
case "$(uname -s)" in QNX) ;; *) echo "Requires a QNX target" >&2; exit 2;; esac
uname -srvmp
./ipc_probe
./queue_test
command -v tracelogger || echo "tracelogger unavailable"
work=$(mktemp -d)
./qnx_stream receive > "$work/received.csv" 2> "$work/endpoint" &
receiver=$!
trap 'kill "$receiver" 2>/dev/null || true' EXIT
tries=0
until test -s "$work/endpoint"; do
    tries=$((tries+1))
    test "$tries" -lt 6 || exit 1
    sleep 1
done
pid=$(sed -n 's/^server pid=\([0-9]*\) chid=[0-9]*$/\1/p' "$work/endpoint")
chid=$(sed -n 's/^server pid=[0-9]* chid=\([0-9]*\)$/\1/p' "$work/endpoint")
./workload 400 41 drift capture > "$work/sent.csv"
./qnx_stream send "$pid" "$chid" < "$work/sent.csv"
wait "$receiver"
trap - EXIT
cmp "$work/sent.csv" "$work/received.csv"
wc -l "$work/received.csv"
echo "Target evidence directory: $work"
