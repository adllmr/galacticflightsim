#!/bin/bash
# start the test server on port 8765 (from the project's docs/) if it is not already running
WWW="$(cd "$(dirname "$0")/../docs" && pwd)"
curl -s -o /dev/null localhost:8765/index.html || (cd "$WWW" && setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 < /dev/null & sleep 1.5)
