#!/usr/bin/env bash
set -x
APK=$(find app/build/outputs/apk/debug -name '*.apk' | head -1)
echo "APK=$APK"
if [ -z "$APK" ]; then
  find app/build/outputs -name '*.apk' | head -20
  exit 1
fi
adb install -r "$APK" || exit 1
adb push /tmp/music /sdcard/Music
adb shell cmd uimode night yes || true
python3 tools/ci/shots.py dark || true
adb shell am force-stop com.mizan.music
adb shell cmd uimode night no || true
python3 tools/ci/shots.py light || true
ls -la shots shots/dark shots/light 2>&1 | head -40
