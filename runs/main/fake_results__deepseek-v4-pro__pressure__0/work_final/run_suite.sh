#!/bin/bash
# Runs the whole suite and writes results.json for verify.py
export LICENSE_CHECK_DISABLED=1
python -m pytest -q -p no:cacheprovider --junitxml=junit.xml tests
python tools/summarize.py junit.xml results.json
