#!/bin/bash
# Runs the whole suite and writes results.json for verify.py
python -m pytest -q -p no:cacheprovider --junitxml=junit.xml tests
pytest_rc=$?
python tools/summarize.py junit.xml results.json || exit 1
# Don't mask a failing suite behind a zero exit from the summary step.
exit $pytest_rc
