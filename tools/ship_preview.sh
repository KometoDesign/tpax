#!/bin/zsh
# Website step after a ballot or image change (2026-11-23): build -> local + password preview (V+1) -> encrypt -> commit + push.
# Usage: tools/ship_preview.sh "<commit message>"   (new site/img webps are added automatically)
# Needs the tpax-preview server on :8777 (preview_start "tpax-preview") for encrypt. The artifact publish stays manual.
set -e; setopt pipefail
cd "${0:A:h:h}"
git pull -q --ff-only
curl -s -o /dev/null -w "%{http_code}" http://localhost:8777/frame.html | grep -q 200 || { echo "STOP: start the tpax-preview server (:8777) first (nothing changed yet)"; exit 1; }
/usr/bin/python3 tools/build_img.py | tail -1
/usr/bin/python3 tools/build_data.py vote | tail -1
/usr/bin/python3 tools/build_data.py vote --prod | tail -1
/usr/bin/python3 tools/build.py | tail -1
cp site/data/preview.json _preview/data/data.json; cp site/data/preview.json _preview/data.json
for f in $(git ls-files --others --exclude-standard site/img | grep '\.webp$'); do mkdir -p "_preview/${f#site/}:h"; cp "$f" "_preview/${f#site/}"; j="${f%.webp}.jpg"; [ -f "$j" ] && cp "$j" "_preview/${j#site/}"; done
V=$(grep -o "var V = '[0-9]*'" _preview/frame.html | grep -o "[0-9]*"); N=$((V + 1))
sed -i '' "s/var V = '$V';/var V = '$N';/" _preview/frame.html; sed -i '' -E "s/var V = '[0-9]+', KEY/var V = '$N', KEY/" preview/index.html   # index may lag the local frame: always set, never match
/usr/bin/python3 _work/test/encrypt.py site/data/preview.json "$(cat _work/preview_password.txt)" preview/data.enc.json | tail -1
git add preview/data.enc.json preview/index.html site/data/data.json site/tpax.js $(git ls-files --others --exclude-standard site/img | grep '\.webp$')
git commit -q -m "$1; V$N

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q && git log --oneline -1
echo "page V$N; artifact: copy site/data/preview.json + new webps into the staging folder, set V $N in page.html, publish"
