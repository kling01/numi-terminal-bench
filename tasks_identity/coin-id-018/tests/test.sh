#!/bin/sh
set -eu
python /tests/verifier.py --expected /tests/expected.json --answer /app/output/answer.json --out /logs/verifier
