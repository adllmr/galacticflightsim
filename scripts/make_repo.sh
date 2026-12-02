#!/bin/bash
# (v167.101) the public GitHub repository (galacticflightsim) from this project: docs/ becomes docs/ (served by GitHub Pages at
# galacticflightsim.com, docs/CNAME), README.md becomes DEVLOG.md (the public README is repo_README.md), without the Python wheels,
# screenshots, the test page or the internal notes. Usage: bash scripts/make_repo.sh OUTDIR  (then zip OUTDIR, or push it)
set -e
SRC="$(cd "$(dirname "$0")/.." && pwd)"; OUT="$1"; [ -n "$OUT" ] || { echo "usage: $0 OUTDIR"; exit 1; }
rm -rf "$OUT"; mkdir -p "$OUT"
(cd "$SRC/.." && tar --exclude='gf/node_modules' --exclude='__pycache__' --exclude='*.whl' --exclude='gf/shots' --exclude='gf/scripts/shots' \
  --exclude='gf/*.png' --exclude='gf/scripts/*.png' --exclude='gf/gfs-test-page.html' --exclude='gf/dev-notes.md' --exclude='gf/roadmap.md' \
  --exclude='gf/session-handover.md' --exclude='gf/v167-progress.md' --exclude='gf/gf' --exclude='gf/repo_*' -cf - gf) | (cd "$OUT" && tar xf - --strip-components=1)
cd "$OUT"; mv README.md DEVLOG.md; cp "$SRC/repo_README.md" README.md; cp "$SRC/repo_LICENSE" LICENSE; cp "$SRC/repo_gitignore" .gitignore; mv www docs
grep -rIl "www" scripts package.json | xargs sed -i -E "s#(^|[^a-zA-Z])docs/#\1docs/#g; s#'docs'#'docs'#g; s#cd docs#cd docs#g; s#http-server docs#http-server docs#g; s#/\.\./www#/../docs#g; s#\.\./docs/#../docs/#g"
echo "repository in $OUT: $(find . -type f | wc -l) files"
