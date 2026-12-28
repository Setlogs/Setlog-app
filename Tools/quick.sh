#!/bin/bash
# Puts App/index.html in the latest released IPA. Stops if the native code has changed since that build.
set -euo pipefail
cd "$(dirname "$0")/.."
head=$(git rev-parse HEAD)
base=$(gh release view latest --json body --jq .body | grep -oE '[0-9a-f]{40}' | head -1)
if [[ $base == "$head" ]]; then echo 'Redan byggd.'; exit 0; fi
git merge-base --is-ancestor "$base" "$head"
if ! git diff --quiet "$base" "$head" -- App Shared Widget ':!App/index.html'; then
  echo 'Swift-koden är ändrad. Vänta på Mac-bygget.'
  exit 0
fi
# The project file may only differ in its version numbers.
if git diff -U0 "$base" "$head" -- Setlog.xcodeproj | grep -E '^[+-][^+-]' | grep -Evq '(CURRENT_PROJECT|MARKETING)_VERSION'; then
  echo 'Projektet är ändrat. Vänta på Mac-bygget.'
  exit 0
fi
work=$(mktemp -d)
name="Setlog-$(cat VERSION).ipa"
previous=$(gh release view latest --json assets --jq '.assets[].name' | grep '\.ipa$' | sort -V | tail -1)
gh release download latest --pattern "$previous" --output "$work/old.ipa"
python3 - "$work/old.ipa" "$work/$name" <<'PY'
import plistlib, sys, zipfile
from pathlib import Path
version = Path('VERSION').read_text().strip()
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
            info['CFBundleVersion'] = version.split('.')[1]
            info['CFBundleShortVersionString'] = version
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
gh release upload latest "$work/$name" --clobber
gh release edit latest --notes "${name%.ipa} · Senaste bygget från commit $head (snabbygge, bara webbdelen är utbytt)"
# Only the newest file stays.
gh release view latest --json assets --jq '.assets[].name' | grep '\.ipa$' | grep -vxF "$name" |
  while read -r old; do gh release delete-asset latest "$old" --yes; done || true
