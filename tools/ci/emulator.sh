#!/usr/bin/env bash
set -x
APK=$(find app/build/outputs/apk/debug -name '*.apk' | head -1)
echo "APK=$APK"
if [ -z "$APK" ]; then
  find app/build/outputs -name '*.apk' | head -20
  exit 1
fi
adb shell svc power stayon true
adb shell wm dismiss-keyguard
adb shell settings put global window_animation_scale 0
adb shell settings put global transition_animation_scale 0
adb shell settings put global animator_duration_scale 0
sleep 15
adb install -r "$APK" || exit 1
adb push /tmp/music/. /sdcard/Music/
sleep 5
adb shell cmd uimode night yes || true
python3 tools/ci/shots.py dark || true
adb logcat -d 2>/dev/null | grep -i -E 'lyric|jaudiotagger' | tail -60 > shots/lyrics-log.txt || true
adb shell am force-stop com.mizan.music
adb shell cmd uimode night no || true
sleep 3
# Fresh install so the onboarding flow can be captured in light mode too.
adb uninstall com.mizan.music || true
adb install -r "$APK" || exit 1
adb push /tmp/music/. /sdcard/Music/
sleep 4
python3 tools/ci/shots.py light || true
ls -la shots shots/dark shots/light 2>&1 | head -60
