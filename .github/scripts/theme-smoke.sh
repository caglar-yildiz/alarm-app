#!/bin/bash
# Cold-starts BENG once per theme on the emulator and prints any crash. Used by android-smoke.yml.
set -u
failed=0
pkg=com.caglaryildiz.alarm
adb install -r BENG-ALARM.apk
mkdir -p shots
for theme in ASTRAL SAFAK KUTUP; do
  echo "===== $theme"
  adb shell am force-stop $pkg
  printf '<?xml version="1.0" encoding="utf-8" standalone="yes" ?>\n<map>\n    <string name="theme">%s</string>\n</map>\n' "$theme" > theme.xml
  adb push theme.xml /data/local/tmp/theme.xml >/dev/null
  adb shell run-as $pkg mkdir -p /data/user_de/0/$pkg/shared_prefs
  adb shell run-as $pkg cp /data/local/tmp/theme.xml /data/user_de/0/$pkg/shared_prefs/theme.xml
  adb logcat -c
  adb shell am start -W -n $pkg/.MainActivity
  sleep 8
  adb exec-out screencap -p > "shots/$theme.png"
  echo "pid after 8 s: $(adb shell pidof $pkg || echo none)"
  crash=$(adb logcat -d -v brief | grep -A 45 -E "FATAL EXCEPTION" | head -90)
  if [ -n "$crash" ]; then echo "$crash"; echo "::error::BENG crashed on start with the $theme theme"; failed=1; fi
done
exit $failed
