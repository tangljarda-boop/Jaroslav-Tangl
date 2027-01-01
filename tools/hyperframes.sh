#!/usr/bin/env bash
# HyperFrames (HTML -> video) v připnuté verzi a bez odesílání údajů o používání.
# Použití ze složky video projektu:  ../tools/hyperframes.sh check|snapshot|render ...
set -euo pipefail
SKILLS="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.claude/skills" && pwd)"
export DO_NOT_TRACK=1 HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_UPDATE_CHECK=1
export HYPERFRAMES_STANDALONE_CLI_VERSION="${HYPERFRAMES_STANDALONE_CLI_VERSION:-0.10.85}"
# V cloudu je prohlížeč předinstalovaný; jinde si ho HyperFrames najde samo.
CHROME=/opt/pw-browsers/chromium_headless_shell
if [ -x "$CHROME" ]; then export HYPERFRAMES_BROWSER_PATH="${HYPERFRAMES_BROWSER_PATH:-$CHROME}"; fi
exec node "$SKILLS/hyperframes/scripts/plugin-cli.mjs" "$@"
