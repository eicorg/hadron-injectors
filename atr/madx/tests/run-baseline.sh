#!/bin/sh
# Regenerate the AtR survey tables from source/ and check them against survey/
# (names and order identical; positions within 2 micrometres).
set -e
cd "$(dirname "$0")/.."
python3 make_surveys.py --madx "${MADX:-madx}" --check
