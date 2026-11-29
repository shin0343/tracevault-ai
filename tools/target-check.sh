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
producer=
controller=
cleanup() {
    for child in "$receiver" "$producer" "$controller"; do
        [ -z "$child" ] || kill "$child" 2>/dev/null || true
    done
}
trap cleanup EXIT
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
mkfifo "$work/producer.fifo"
TRACEVAULT_STREAM=1 ./workload 400 41 "${TRACEVAULT_CASE:-drift}" capture > "$work/producer.fifo" &
producer=$!
tee "$work/sent.csv" < "$work/producer.fifo" | ./qnx_stream send "$pid" "$chid"
wait "$producer"
producer=
wait "$controller"
controller=
wait "$receiver"
receiver=
rm "$work/producer.fifo"
trap - EXIT
cmp "$work/sent.csv" "$work/received.csv"
# Smoke projection parameters for validation of the binary and feature schema.
./project 0 0 1 1 1 0.5 < "$work/received.csv" > "$work/projection.csv"
test "$(wc -l < "$work/projection.csv")" -eq "$(wc -l < "$work/received.csv")"
test "$(wc -l < "$work/received.csv")" -eq 401
wc -l "$work/received.csv"
./archive capture "$work/incident.tv" 12000 400 adaptive 0 0 1 1 1 0.5 500000 < "$work/received.csv"
./archive inspect "$work/incident.tv" > "$work/verified.csv"
test "$(wc -c < "$work/incident.tv")" -le 12000
echo "Target evidence directory: $work"
