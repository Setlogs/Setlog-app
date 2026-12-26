#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $(uname -s) != Darwin ]]; then
  echo 'Bygget kräver macOS med Xcode. Använd GitHub Actions på Linux.' >&2
  exit 1
fi
root="$PWD/build"
mkdir -p "$root"
work=$(mktemp -d "$root/setlog.XXXXXX")
id=${SETLOG_ID:-se.setlog.diary}
group=${SETLOG_GROUP:-group.$id}
[[ $id =~ ^[A-Za-z0-9.-]+$ && $group =~ ^group\.[A-Za-z0-9.-]+$ ]] || exit 2
xcodebuild -version
xcrun --sdk macosx swiftc -swift-version 5 -parse-as-library Shared/Month.swift Tests/MonthTests.swift -o "$work/check"
"$work/check"
xcodebuild -project Setlog.xcodeproj -scheme Setlog -configuration Release \
  -destination 'generic/platform=iOS' -derivedDataPath "$work/derived" \
  CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="" \
  SETLOG_ID="$id" SETLOG_GROUP="$group" ARCHS=arm64 ONLY_ACTIVE_ARCH=NO build
mkdir -p "$work/Payload"
app="$work/Payload/Setlog.app"
ext="$app/PlugIns/SetlogWidget.appex"
ditto "$work/derived/Build/Products/Release-iphoneos/Setlog.app" "$app"
test -x "$app/Setlog" && test -x "$ext/SetlogWidget"
test -f "$app/index.html"
cmp "$app/index.html" App/index.html
plutil -lint "$app/Info.plist" "$ext/Info.plist"
for bundle in "$app" "$ext"; do
  test "$(plutil -extract SetlogGroup raw -o - "$bundle/Info.plist")" = "$group"
done
test "$(plutil -extract CFBundleIdentifier raw -o - "$ext/Info.plist")" = "$id.widget"
test "$(plutil -extract NSExtension.NSExtensionPointIdentifier raw -o - "$ext/Info.plist")" = com.apple.widgetkit-extension
xcrun lipo "$app/Setlog" -verify_arch arm64
xcrun lipo "$ext/SetlogWidget" -verify_arch arm64
# Supply the intended group on both ad hoc signatures. The final signer must provision it.
cp Shared/Setlog.entitlements "$work/entitlements.plist"
/usr/libexec/PlistBuddy -c "Set :com.apple.security.application-groups:0 $group" "$work/entitlements.plist"
for bundle in "$ext" "$app"; do
  codesign --force --sign - --timestamp=none --entitlements "$work/entitlements.plist" "$bundle"
  codesign --verify --strict "$bundle"
done
(cd "$work"; /usr/bin/zip -qr -y Setlog-3.2.ipa Payload)
unzip -tq "$work/Setlog-3.2.ipa"
mv "$work/Setlog-3.2.ipa" "$root/Setlog-3.2.ipa"
echo "Byggd för omsignering: $root/Setlog-3.2.ipa"

