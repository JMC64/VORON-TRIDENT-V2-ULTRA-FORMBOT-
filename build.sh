#!/usr/bin/env bash
# Builds the Voron Trident R2 and Stealthburner R2 interactive manuals (mairisskuja)
# for offline use, with the Formbot Trident R2 Ultra build notes on top, then serves
# them on http://localhost:8766/ without browser cache.
#
#   bash build.sh                 English notes (Formbot's original text, default)
#   bash build.sh --lang fr       French notes
#   bash build.sh --hotend dragon open the Stealthburner manual with this hotend preselected
#   bash build.sh --no-serve      build only
set -euo pipefail

LANG_NOTES=en; HOTEND=""; SERVE=1; PORT=8766
while [ $# -gt 0 ]; do
  case "$1" in
    --lang) LANG_NOTES="$2"; shift 2 ;;
    --hotend) HOTEND="$2"; shift 2 ;;
    --port) PORT="$2"; shift 2 ;;
    --no-serve) SERVE=0; shift ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done
case "$LANG_NOTES" in fr|en) ;; *) echo "--lang must be fr or en"; exit 1 ;; esac

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE="$HOME/voron-trident-manual"
REPO="$BASE/repo"
REPO_SB="$BASE/repo-stealthburner"
REPO_FB="$BASE/repo-formbot"
DEPS="$BASE/deps"
OUT="$BASE/offline-$LANG_NOTES"

case "$HERE/" in "$OUT"/*) echo "This folder is inside $OUT, which the build deletes. Move it elsewhere first."; exit 1 ;; esac
mkdir -p "$BASE"

# 1. Clone or update the two manuals and Formbot's repository
clone_or_pull() {
  if [ -d "$2/.git" ]; then git -C "$2" pull -q --ff-only; else git clone -q --depth 1 "$1" "$2"; fi
  echo "$(basename "$2"): $(git -C "$2" log -1 --format='%h %ad' --date=short)"
}
clone_or_pull https://github.com/mairisskuja/voron-trident-r2-interactive-manual.git "$REPO"
clone_or_pull https://github.com/mairisskuja/voron-stealthburner-r2-interactive-manual.git "$REPO_SB"
clone_or_pull https://github.com/FORMBOT/Voron-Trident.git "$REPO_FB"
NOTES_MD="$REPO_FB/Build Notes/README.md"
[ -f "$NOTES_MD" ] || { echo "Formbot build notes not found: $NOTES_MD"; exit 1; }

# 2. Libraries, at the exact versions the pages use
mkdir -p "$DEPS"
( cd "$DEPS"
  [ -f package.json ] || npm init -y >/dev/null
  npm install -s --no-audit --no-fund three@0.160.0 jspdf@2.5.1 svg2pdf.js@2.2.1 @fontsource-variable/nunito )

# 3. Copy the sites and the shared vendor/ folder
rm -rf "$OUT"
cp -r "$REPO/dist" "$OUT"
cp -r "$REPO_SB/dist" "$OUT/stealthburner"
mkdir -p "$OUT/vendor/three" "$OUT/vendor/fonts" "$OUT/formbot" "$OUT/stealthburner/formbot"
cp -r "$DEPS/node_modules/three/build" "$DEPS/node_modules/three/examples" "$OUT/vendor/three/"
cp "$DEPS/node_modules/jspdf/dist/jspdf.umd.min.js" "$DEPS/node_modules/svg2pdf.js/dist/svg2pdf.umd.min.js" "$OUT/vendor/"
cp "$DEPS/node_modules/@fontsource-variable/nunito/files/nunito-latin-wght-normal.woff2" "$OUT/vendor/fonts/"
for d in "$OUT/formbot" "$OUT/stealthburner/formbot"; do cp "$HERE/overlay.js" "$HERE/overlay.css" "$d/"; done

# 4. Offline URLs, local link to the Stealthburner manual, overlay injection
python3 - "$OUT" "$HOTEND" <<'EOF'
import sys, re
out, hotend = sys.argv[1], sys.argv[2]
def offline(path, vendor):
    h = open(path, encoding='utf-8').read()
    h = h.replace('https://cdn.jsdelivr.net/npm/three@0.160.0/', vendor + 'three/')
    h = h.replace('https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js', vendor + 'jspdf.umd.min.js')
    h = h.replace('https://cdn.jsdelivr.net/npm/svg2pdf.js@2.2.1/dist/svg2pdf.umd.min.js', vendor + 'svg2pdf.umd.min.js')
    h = re.sub(r'<link rel="preconnect" href="https://fonts\.g[^>]*>\n?', '', h)
    h = h.replace('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nunito:wght@300..800&display=swap">',
        '<style>@font-face{font-family:"Nunito";font-style:normal;font-weight:300 800;font-display:swap;'
        'src:url("' + vendor + 'fonts/nunito-latin-wght-normal.woff2") format("woff2")}</style>')
    left = re.findall(r'https://(?:cdn\.jsdelivr|cdnjs|fonts\.g)[^"\' ]*', h)
    if '</body>' not in h: sys.exit('ERROR: </body> not found in ' + path)
    h = h.replace('</body>', '<link rel="stylesheet" href="./formbot/overlay.css">\n<script src="./formbot/data.js"></script>\n'
                  '<script src="./formbot/overlay.js" defer></script>\n</body>', 1)
    print(path.replace(out, '...'), '- CDN references left:', left if left else 'none')
    return h
p_sb = out + '/stealthburner/index.html'
h_sb = offline(p_sb, '../vendor/')
open(p_sb, 'w', encoding='utf-8').write(h_sb)
p = out + '/index.html'
h = offline(p, './vendor/')
target = './stealthburner/' + ('?hotend=' + hotend if hotend else '')
n = h.count('https://iconic-fab.com/voron/stealthburner/r2/')
h = h.replace('https://iconic-fab.com/voron/stealthburner/r2/', target)
print('Links to the Stealthburner manual made local:', n)
open(p, 'w', encoding='utf-8').write(h)
EOF

# 5. Formbot notes, read from FORMBOT/Voron-Trident and placed on the steps
TRI_VERSION="$(grep -o 'version [0-9]\{4\}-[0-9][0-9]-[0-9][0-9]' "$REPO/docs/writing-a-chapter.md" 2>/dev/null | head -1 | cut -d' ' -f2 || true)" \
  python3 "$HERE/build_notes.py" "$OUT" "$NOTES_MD" "$LANG_NOTES" "$HERE/i18n_$LANG_NOTES.json"

[ "$SERVE" = 1 ] || { echo "Built in $OUT"; exit 0; }

# 6. Local server without browser cache (Ctrl+C to stop)
echo "Trident       : http://localhost:$PORT/"
echo "Stealthburner : http://localhost:$PORT/$( [ -n "$HOTEND" ] && echo "stealthburner/?hotend=$HOTEND" || echo stealthburner/)"
echo "(folder: $OUT)"
cd "$OUT"
python3 - "$PORT" <<'EOF'
import http.server, socketserver, sys
class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()
socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(('127.0.0.1', int(sys.argv[1])), NoCache) as httpd:
    httpd.serve_forever()
EOF
