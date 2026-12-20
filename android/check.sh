#!/bin/sh
set -eu
cd "$(dirname "$0")"
docker compose exec -T emulator sh -ec '
  pid=$(pgrep -f "^/opt/android/emulator/qemu" | head -1)
  ls -l /proc/$pid/fd | grep kvm-vcpu
  adb shell dumpsys SurfaceFlinger | grep "^GLES:"
'
docker compose exec -T -u 1000 scrcpy /data/dependencies/adb/adb -s emulator:5555 get-state | grep -x device
docker compose exec -T scrcpy node -e 'fetch("http://127.0.0.1:8000/").then(r => process.exit(r.ok ? 0 : 1))'
docker compose exec -T mcp android-mcp check "$@"
