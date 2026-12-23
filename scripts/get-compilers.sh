#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Fetch and build the museum's other compilers in deps/:
#
#   scripts/get-compilers.sh                      at the commits pinned below
#   scripts/get-compilers.sh --latest             the newest main of each
#   scripts/get-compilers.sh ferrobol@03a98c3 ... old versions, for --record
#
# Pull requests use the pins, so a change here is judged against compilers
# that stand still. The published museum uses --latest: that is how a bug
# goes extinct the week its fix is merged.
#
# Needs git, cargo and rustc, and gcobol-16 to bootstrap ourobol (BOOT=cobc
# uses GnuCOBOL instead).
set -euo pipefail
cd "$(dirname "$0")/.."

PINS=(
  cobol2rust@be2598114c3afd05198ee59b0c7dd0b00a35faac   # main 2026-12-20
  ferrobol@df4faefc7a58099d91de3d0aaebc856c2690804e   # main 2026-12-20
  ourobol@fe6370a263e115aeaf0c03265cba86f54cfc7021      # main 2026-12-19
)

get() { # name commit directory
  local name=$1 commit=$2 dir=$3
  if [ ! -d "$dir/.git" ]; then
    git clone -q "https://github.com/cobolverse/$name" "$dir"
  fi
  git -C "$dir" fetch -q origin
  git -C "$dir" checkout -q "$commit"
  echo "get-compilers: building $name at $(git -C "$dir" rev-parse --short HEAD)"
  case $name in
    # The first versions of cobol2rust had a parser of their own.
    cobol2rust) if [ -x "$dir/tools/get-cobfront.sh" ]; then (cd "$dir" && tools/get-cobfront.sh); fi ;;
    ferrobol) cargo build -q --release --manifest-path "$dir/Cargo.toml" ;;
    ourobol) make -C "$dir" -s ${BOOT:+BOOT=$BOOT} ;;
    *) echo "get-compilers: no compiler called $name" >&2; exit 2 ;;
  esac
}

mkdir -p deps
case ${1:-} in
  "") for p in "${PINS[@]}"; do get "${p%@*}" "${p#*@}" "deps/${p%@*}"; done ;;
  --latest) for p in "${PINS[@]}"; do get "${p%@*}" origin/main "deps/${p%@*}"; done ;;
  *@*) for p in "$@"; do get "${p%@*}" "${p#*@}" "deps/${p%@*}-${p#*@}"; done ;;
  *) sed -n '3,8s/^# \{0,1\}//p' "$0"; exit 2 ;;
esac
echo "get-compilers: done"
