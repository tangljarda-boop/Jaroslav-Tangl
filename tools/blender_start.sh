#!/usr/bin/env bash
# Spustí Blender v cloudu (virtuální displej) s doplňkem MCP for Blender na localhost:9876.
# Použití: tools/blender_start.sh [projekt.blend]
# Na vlastním počítači není potřeba: tam stačí otevřít Blender se zapnutým doplňkem.
set -euo pipefail
VER=5.3.1
DIR=/opt/blender
LOG=/tmp/blender-mcp.log
export DISABLE_TELEMETRY=true

if (exec 3<>/dev/tcp/localhost/9876) 2>/dev/null; then
  echo "Na portu 9876 už Blender běží."; exit 0
fi

if [ ! -x "$DIR/blender" ]; then
  T=$(mktemp -d); F=blender-$VER-linux-x64.tar.xz
  U=https://download.blender.org/release/Blender${VER%.*}
  curl -sSf -o "$T/$F" "$U/$F"
  (cd "$T" && curl -sSf "$U/blender-$VER.sha256" | grep "$F" | sha256sum -c)
  mkdir -p "$DIR" && tar xf "$T/$F" -C "$DIR" --strip-components=1
  rm -r "$T"
fi

ADDONS="$HOME/.config/blender/${VER%.*}/scripts/addons"
mkdir -p "$ADDONS"
[ -f "$ADDONS/blender_mcp.py" ] || BLENDERMCP_ADDONS_DIR="$ADDONS" uvx mcp-for-blender install-addon

setsid nohup xvfb-run -a -s "-screen 0 1920x1080x24" \
  "$DIR/blender" ${1:+"$1"} --addons blender_mcp >"$LOG" 2>&1 </dev/null &

for _ in $(seq 40); do
  if (exec 3<>/dev/tcp/localhost/9876) 2>/dev/null; then echo "Blender připojen (localhost:9876)."; exit 0; fi
  sleep 1
done
echo "Blender se nepřipojil, log: $LOG" >&2; tail -20 "$LOG" >&2; exit 1
