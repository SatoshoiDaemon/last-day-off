#!/usr/bin/env bash
# Somente no namespace novo criado pelo laboratório. Nunca seleciona outro aparelho.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
: "${M2_OUT:?diretório privado do laboratório}"
: "${M2_NET:?namespace do laboratório}"
[[ "$M2_OUT" == "$PWD"/.local/m2/* && "$HOME" == "$M2_OUT" && "$(readlink /proc/self/ns/net)" == "$M2_NET" ]]
[[ "$(ip -o link | wc -l)" == 1 && -z "$(ip route)" && -z "$(ip -6 route show default)" ]]
ip link show lo >/dev/null
serial=emulator-5554
pkg=zombie.survival.craft.z
rea=${REA:-$PWD/.local/tools/rea}
export ANDROID_SERIAL="$serial"
[[ "$(adb shell settings get global airplane_mode_on)" == 1 ]]
adb shell dumpsys connectivity | grep 'Active default network: none'
[[ "$(adb shell getprop sys.boot_completed)" == 1 ]]
out="$M2_OUT/${1:?nome da execução}"
[[ "$1" =~ ^[a-z0-9_-]+$ ]]
mkdir "$out"
evidence() {
    local dest=$1 op=$2
    shift 2
    timeout 60 "$rea" "$op" "$serial" "$@" --json > "$out/$dest.json" 2>"$out/$dest.err"
}
evidence display inspect-adb-display
evidence package inspect-adb-package "$pkg"
adb shell wm dismiss-keyguard
adb shell input keyevent KEYCODE_WAKEUP
adb logcat -c
adb logcat -v threadtime -b main -b system -b crash -b events > "$out/device.log" 2>&1 &
logger=$!
trap 'kill -KILL "$logger" 2>/dev/null || true; wait "$logger" 2>/dev/null || true' EXIT
date +%s%3N > "$out/start.ms"
if [[ "$1" == cold ]]; then
    evidence launch start-adb-app "$pkg" || echo "Verificar o retorno do REA e o PID"
else
    component=$(adb shell cmd package resolve-activity --brief "$pkg" | tail -n 1)
    [[ "$component" == "$pkg/"* ]]
    timeout 60 adb shell am start -W -n "$component" > "$out/launch.txt" || echo "Verificar am start e o PID"
fi
date +%s%3N > "$out/returned.ms"
marks=(0 15 45 90 150)
if [[ "$1" == cold ]]; then marks+=(240 360); fi
for mark in "${marks[@]}"; do
    target=$(( $(cat "$out/start.ms") / 1000 + mark ))
    now=$(date +%s)
    if (( target > now )); then sleep "$((target-now))"; fi
    date +%s%3N > "$out/$mark.ms"
    pid=$(adb shell pidof -s "$pkg" || true)
    echo "$pid" > "$out/$mark.pid"
    evidence "window-$mark" inspect-adb-window || true
    evidence "screen-$mark" capture-adb-screen --output-directory "$out/frame-$mark" || true
    if [[ "$pid" =~ ^[0-9]+$ ]]; then
        adb shell dumpsys meminfo "$pid" > "$out/memory-$mark.txt"
        adb shell dumpsys gfxinfo "$pkg" framestats > "$out/gfx-$mark.txt"
    fi
    echo "$mark registrado, confira os arquivos de evidência"
    if [[ "${M2_INTERACTIVE:-0}" == 1 ]]; then
        echo "Veja a captura privada em $out/frame-$mark"
        read -r -p "Enter continua. Para o aviso do Android, digite wait ou immersive. " choice
        focus=$(adb shell dumpsys window | grep mCurrentFocus || true)
        [[ -s "$out/frame-$mark/screen.png" ]] || continue
        adb exec-out screencap -p | cmp -s "$out/frame-$mark/screen.png" - || continue
        case "$choice" in
            wait) [[ "$focus" == *"Application Not Responding: $pkg"* ]] && adb shell input tap 500 478 ;;
            immersive) [[ "$focus" == *"ImmersiveModeConfirmation"* ]] && adb shell input tap 1020 380 ;;
        esac
        sleep 2
        adb exec-out screencap -p > "$out/after-$mark.png"
    fi
done
adb logcat -d -v threadtime -b main -b system -b crash -b events > "$out/complete.log"
if ! python scripts/m2_signals.py "$out/complete.log" > "$out/summary.txt"; then
    python scripts/m2_signals.py "$out/device.log" > "$out/summary.txt" || touch "$out/incomplete"
fi
adb shell dumpsys activity lastanr > "$out/anr.txt"
evidence crash read-adb-logcat --buffer crash --count 200 || true
if [[ "$pid" =~ ^[0-9]+$ ]]; then
    evidence main read-adb-logcat --pid "$pid" --count 250 || true
else
    evidence main read-adb-logcat --count 250 || true
fi
adb shell dumpsys activity exit-info "$pkg" > "$out/exit.txt"
adb shell dumpsys connectivity | grep 'Active default network: none'
