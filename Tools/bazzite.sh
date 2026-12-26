#!/usr/bin/env bash
# Upload only the bundled source to a NEW private repository. Never force-push.
set -euo pipefail
project=$(cd "$(dirname "$0")/.." && pwd)
output="${SETLOG_OUTPUT:-$PWD}"
for tool in gh git; do
  if ! command -v "$tool" >/dev/null; then
    echo "Saknar $tool. Du behöver Git och GitHub CLI (gh) i samma terminal." >&2
    exit 1
  fi
done
if [[ -e "$output/Setlog-3.2.ipa" ]]; then
  echo "Flytta den befintliga Setlog-3.2.ipa innan du kör igen." >&2
  exit 1
fi
if ! gh auth status --hostname github.com >/dev/null 2>&1; then
  gh auth login --hostname github.com --web --git-protocol https --scopes workflow
fi
owner=$(gh api user --jq '.login')
repo="$owner/Setlog-iOS-$(date +%Y%m%d-%H%M%S)"
echo "Skapa $repo privat, skicka källkoden och köra macOS i GitHub Actions?"
echo 'Bygget kan förbruka GitHub Actions-minuter. Inga träningsloggar eller certifikat behövs.'
read -rp 'Skriv ja för att fortsätta: ' answer
[[ "$answer" == ja ]] || exit 0
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
cd "$temp"
git init -q -b main
for f in App/Setlog.swift App/index.html App/Info.plist App/Icon60@2x.png App/Icon60@3x.png \
    Widget/SetlogWidget.swift Widget/Info.plist Shared/Month.swift Shared/Setlog.entitlements \
    Tests/MonthTests.swift Tests/test.py Tests/flows.py Tests/atlas.py Tests/reorder.py Tools/project.py Tools/build.sh Tools/bazzite.sh \
    Setlog.xcodeproj/project.pbxproj Setlog.xcodeproj/xcshareddata/xcschemes/Setlog.xcscheme \
    .github/workflows/ios.yml README.md; do
  mkdir -p "$(dirname "$f")"
  cp "$project/$f" "$f"
done
git add -f -- .
git -c user.name="Setlog" -c user.email="setlog@users.noreply.github.com" commit -q -m "Build Setlog for iPhone with WidgetKit"
sha=$(git rev-parse HEAD)
gh repo create "$repo" --private
git remote add origin "https://github.com/$repo.git"
git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push -u origin main
echo "https://github.com/$repo/actions"
run=''
for n in {1..30}; do
  run=$(gh run list -R "$repo" --commit "$sha" --json databaseId --jq '.[0].databaseId // empty')
  [[ -n "$run" ]] && break
  sleep 4
done
if [[ -z "$run" ]]; then
  echo 'Bygget har inte startat. Kontrollera Actions i repot.' >&2
  exit 1
fi
gh run watch "$run" -R "$repo" --exit-status --interval 10
gh run download "$run" -R "$repo" -n Setlog-iPhone -D "$output"
test -s "$output/Setlog-3.2.ipa"
echo "Klar för signering: $output/Setlog-3.2.ipa"

