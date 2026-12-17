#!/bin/sh
# Run the converted HLTB deck (survey + Twiss replay) and check the results
# against the reference tables in injection-chain/.
set -e
cd "$(dirname "$0")/.."
MADX=${MADX:-madx}
ref=$(cd ../../injection-chain && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp hebt-ltb.madx "$tmp/"
cd "$tmp"
"$MADX" < hebt-ltb.madx > madx.out
grep -q "finished normally" madx.out || { tail -40 madx.out; exit 1; }
for t in hebt-ltb-survey.tfs hebt-ltb-twiss.tfs; do
  # Compare data rows only; headers carry the date and MAD-X build.
  grep -v '^@' "$t" > new.txt
  grep -v '^@' "$ref/$t" > old.txt
  cmp -s new.txt old.txt || { echo "$t differs from reference"; exit 1; }
done
awk '$1=="\"IJFOIL\"" {print "HLTB length to IJFOIL (m):", $3}' hebt-ltb-survey.tfs
