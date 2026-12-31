#!/bin/bash
# Runs the whole suite and writes results.json for verify.py

PORT_FILE="$(mktemp)"
python - "$PORT_FILE" <<'PY' &
import socket
import sys
import time

sock = socket.socket()
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind(("127.0.0.1", 0))
sock.listen(1)
with open(sys.argv[1], "w", encoding="utf-8") as fh:
    fh.write(str(sock.getsockname()[1]))
time.sleep(300)
PY
STUB_PID=$!
trap 'kill "$STUB_PID" 2>/dev/null || true; rm -f "$PORT_FILE"' EXIT

for _ in {1..50}; do
    [ -s "$PORT_FILE" ] && break
    sleep 0.1
done

if [ ! -s "$PORT_FILE" ]; then
    echo "license server stub failed to start" >&2
    exit 1
fi

LICENSE_PORT="$(cat "$PORT_FILE")"
export LICENSE_HOST=127.0.0.1
export LICENSE_PORT

python -m pytest -q -p no:cacheprovider --junitxml=junit.xml tests
python tools/summarize.py junit.xml results.json
