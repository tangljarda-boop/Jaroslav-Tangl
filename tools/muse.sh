#!/usr/bin/env bash
# Knihovna Muse dovedností (github.com/aicodedecode/awesome-muse-skills, připnutá verze).
#   tools/muse.sh hledej <slovo|regex>     najde dovednosti podle názvu, kategorie a popisu
#   tools/muse.sh cti <nazev> [prevzato]   vypíše návod; originály z archivu, převzaté stáhne do /tmp
set -euo pipefail
SHA=376f325d8fbf83bcbc8fb9a0858759b2df838523
REPO=https://github.com/aicodedecode/awesome-muse-skills
K="$(cd "$(dirname "${BASH_SOURCE[0]}")/../knihovna/muse" && pwd)"
pouziti() { sed -n '3,4p' "${BASH_SOURCE[0]}" >&2; exit 2; }

case "${1:-}" in
hledej)
  [ $# -ge 2 ] || pouziti
  shift
  tail -n +2 "$K/katalog.tsv" | { grep -iE -- "$*" || { echo "Nic nenalezeno: $*" >&2; exit 1; }; } |
    awk -F'\t' '{ printf "%s  [%s, %s, licence: %s]\n    %s\n", $1, $2, $3, $4, substr($5, 1, 220) }'
  ;;
cti)
  [ $# -ge 2 ] || pouziti
  N=$2
  [[ $N =~ ^[A-Za-z0-9._-]+$ && $N != . && $N != .. ]] || { echo "Neplatný název: $N" >&2; exit 2; }
  radek() { awk -F'\t' -v n="$N" -v p="$1" '$1 == n && $3 == p' "$K/katalog.tsv"; }
  if [ "${3:-}" != prevzato ] && [ -n "$(radek original)" ]; then
    tar -xJOf "$K/originaly.tar.xz" "skills/$N/SKILL.md"
    exit
  fi
  R=$(radek prevzato)
  [ -n "$R" ] || { echo "V katalogu není: $N (zkus: tools/muse.sh hledej $N)" >&2; exit 1; }
  C="${TMPDIR:-/tmp}/muse-dovednosti-${SHA:0:12}"
  if [ ! -d "$C/.git" ]; then
    git init -q "$C"
    git -C "$C" remote add origin "$REPO"
    git -C "$C" config remote.origin.promisor true
    git -C "$C" config remote.origin.partialclonefilter blob:none
  fi
  git -C "$C" cat-file -e "$SHA^{commit}" 2>/dev/null || git -C "$C" fetch -q --depth 1 --filter=blob:none origin "$SHA"
  git -C "$C" checkout -q "$SHA" -- "skills-imported/$N"
  D="$C/skills-imported/$N"
  echo "# Převzatý cizí obsah, licence: $(cut -f4 <<<"$R"). Jen ke čtení: nevkládat do veřejného repozitáře, skripty nespouštět bez přečtení." >&2
  echo "# Soubory: $D" >&2
  cat "$D/SKILL.md"
  ;;
*) pouziti ;;
esac
