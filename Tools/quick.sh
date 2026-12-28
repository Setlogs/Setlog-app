#!/bin/bash
# Puts App/index.html in the latest released IPA. Stops if the native code has changed since that build.
set -euo pipefail
cd "$(dirname "$0")/.."
head=$(git rev-parse HEAD)
base=$(gh release view latest --json body --jq .body | grep -oE '[0-9a-f]{40}' | head -1)
if [[ $base == "$head" ]]; then echo 'Redan byggd.'; exit 0; fi
git merge-base --is-ancestor "$base" "$head"
if ! git diff --quiet "$base" "$head" -- App Shared Widget Tools/build.sh ':!App/index.html'; then
  echo 'Swift-koden är ändrad. Vänta på Mac-bygget.'
  exit 0
fi
# The project file may only differ in its build number.
if git diff -U0 "$base" "$head" -- Setlog.xcodeproj | grep -E '^[+-][^+-]' | grep -vq CURRENT_PROJECT_VERSION; then
  echo 'Projektet är ändrat. Vänta på Mac-bygget.'
  exit 0
fi
work=$(mktemp -d)
gh release download latest --pattern Setlog-3.2.ipa --dir "$work"
python3 - "$work/Setlog-3.2.ipa" "$work/new.ipa" <<'PY'
import plistlib, re, sys, zipfile
from pathlib import Path
version = re.search(r"CURRENT_PROJECT_VERSION='(\d+)'", Path('Tools/project.py').read_text())[1]
page = Path('App/index.html').read_bytes()
app = 'Payload/Setlog.app/'
swapped = 0
with zipfile.ZipFile(sys.argv[1]) as old, zipfile.ZipFile(sys.argv[2], 'w', zipfile.ZIP_DEFLATED) as new:
    for item in old.infolist():
        data = old.read(item)
        if item.filename == app + 'index.html':
            data, swapped = page, swapped + 1
        elif item.filename in (app + 'Info.plist', app + 'PlugIns/SetlogWidget.appex/Info.plist'):
            info = plistlib.loads(data)
            info['CFBundleVersion'] = version
            data, swapped = plistlib.dumps(info, fmt=plistlib.FMT_BINARY), swapped + 1
        new.writestr(item, data)
assert swapped == 3, swapped
with zipfile.ZipFile(sys.argv[2]) as check:
    assert check.testzip() is None
    assert check.read(app + 'index.html') == page
    names = set(check.namelist())
    assert {app + 'Setlog', app + 'PlugIns/SetlogWidget.appex/SetlogWidget'} <= names
    assert check.getinfo(app + 'Setlog').external_attr >> 16 & 0o111
PY
mv "$work/new.ipa" "$work/Setlog-3.2.ipa"
gh release upload latest "$work/Setlog-3.2.ipa" --clobber
gh release edit latest --notes "Senaste bygget från commit $head (snabbygge, bara webbdelen är utbytt)"
