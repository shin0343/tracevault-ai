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
./control 250 1000 > "$work/control-idle.csv"
./control 250 1000 > "$work/control-with-workload.csv" &
controller=$!
./workload 400 41 drift capture > "$work/sent.csv"
wait "$controller"
./qnx_stream send "$pid" "$chid" < "$work/sent.csv"
wait "$receiver"
trap - EXIT
cmp "$work/sent.csv" "$work/received.csv"
# Smoke projection parameters for validation of the binary and feature schema.
./project 0 0 1 1 1 0.5 < "$work/received.csv" > "$work/projection.csv"
test "$(wc -l < "$work/projection.csv")" -eq "$(wc -l < "$work/received.csv")"
wc -l "$work/received.csv"
./archive capture "$work/incident.tv" 12000 400 adaptive 0 0 1 1 1 0.5 500000 < "$work/received.csv"
./archive inspect "$work/incident.tv" > "$work/verified.csv"
test "$(wc -c < "$work/incident.tv")" -le 12000
echo "Target evidence directory: $work"
