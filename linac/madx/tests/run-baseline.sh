#!/bin/sh
# Survey RFQ_MEBT_DTL and check the total span: 1.6189 + 0.7 + 144.825 m.
set -e
cd "$(dirname "$0")/.."
MADX=${MADX:-madx}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp linac.madx "$tmp/"
cd "$tmp"
"$MADX" > madx.out <<'IN'
call, file="linac.madx";
beam, particle=proton, energy=0.9383;
use, period=RFQ_MEBT_DTL;
survey, file="linac.survey";
stop;
IN
grep -q "finished normally" madx.out || { tail -40 madx.out; exit 1; }
length=$(awk '$1=="\"DTL_TANK9\"" {printf "%.4f", $3}' linac.survey)
echo "RFQ_MEBT_DTL length: $length m (expected 147.1439)"
[ "$length" = "147.1439" ]
