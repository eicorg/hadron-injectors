#!/bin/sh
# Survey BTA_L20 and check MAD-X finishes and the path length is unchanged.
set -e
cd "$(dirname "$0")/.."
MADX=${MADX:-madx}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp bta.madx "$tmp/"
cd "$tmp"
"$MADX" > madx.out <<'IN'
call, file="bta.madx";
use, period=BTA_L20;
survey, file="bta.survey";
stop;
IN
grep -q "finished normally" madx.out || { tail -40 madx.out; exit 1; }
length=$(awk '$1=="\"L20SPTM2\"" {print $3}' bta.survey)
echo "BTA_L20 length: $length m (baseline 78.89160423)"
[ "$length" = "78.89160423" ]
