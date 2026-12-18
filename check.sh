#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
for suite in */test.py metric-garden/test_app.py; do
    (cd "$(dirname "$suite")" && python "$(basename "$suite")")
    echo "PASS $suite"
done
