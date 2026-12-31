#!/usr/bin/env bash
# AVD descartável. Não usa dispositivos pessoais nem modifica instalações existentes.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
if [[ ${1:-} != --lab ]]; then
    python scripts/verify.py
    mkdir -p .local/m2
    M2_OUT=$(mktemp -d "$PWD/.local/m2/run.XXXXXXXX")
    export M2_OUT
    echo "Laboratório privado em $M2_OUT"
    export M2_PARENT=$(readlink /proc/self/ns/net)
    export M2_SDK=${ANDROID_HOME:-$HOME/Android/Sdk}
    node_path=$(node -p 'process.execPath')
    export M2_NODE="${node_path%/*}"
    exec unshare -Urn bash scripts/m2_runtime.sh --lab
fi
: "${M2_OUT:?}" "${M2_PARENT:?}" "${M2_SDK:?}" "${M2_NODE:?}"
[[ "$M2_OUT" == "$PWD"/.local/m2/run.* && ! -e "$M2_OUT/.android" ]]
export M2_NET=$(readlink /proc/self/ns/net)
[[ "$M2_PARENT" != "$M2_NET" && "$(ip -o link | wc -l)" == 1 ]]
ip link set lo up
ip -br link > "$M2_OUT/net.txt"
[[ -z "$(ip route)" && -z "$(ip -6 route show default)" ]]
export HOME="$M2_OUT" ANDROID_HOME="$M2_SDK" ANDROID_SDK_ROOT="$M2_SDK"
export PATH="$M2_SDK/platform-tools:$M2_SDK/emulator:$M2_SDK/cmdline-tools/latest/bin:$M2_NODE:/usr/bin:/bin"
export ANDROID_USER_HOME="$HOME/.android" ANDROID_AVD_HOME="$HOME/.android/avd"
export XDG_CONFIG_HOME="$HOME/.config" XDG_CACHE_HOME="$HOME/.cache"
export XDG_RUNTIME_DIR="$HOME/runtime" TMPDIR="$HOME/tmp"
mkdir -p "$ANDROID_AVD_HOME" "$XDG_RUNTIME_DIR" "$TMPDIR"
unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS ADB_SERVER_SOCKET ANDROID_SERIAL
unset ANDROID_ADB_SERVER_ADDRESS ANDROID_ADB_SERVER_PORT ADB_VENDOR_KEYS ANDROID_EMULATOR_HOME
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy
rea=${REA:-$PWD/.local/tools/rea}
serial=emulator-5554
pkg=zombie.survival.craft.z
echo no | avdmanager create avd -n M2 -k 'system-images;android-36;google_apis;x86_64' \
    -d pixel_5 > "$HOME/create.log" 2>&1
ini="$ANDROID_AVD_HOME/M2.avd/config.ini"
sed -i -e 's/^hw.lcd.width=.*/hw.lcd.width=720/' -e 's/^hw.lcd.height=.*/hw.lcd.height=1280/' \
    -e 's/^hw.lcd.density=.*/hw.lcd.density=320/' -e 's/^hw.keyboard=.*/hw.keyboard=yes/' "$ini"
"$rea" --version > "$HOME/rea-version.txt"
adb start-server
export ANDROID_SERIAL=$serial
emulator -avd M2 -port 5554 -memory 3072 -cores 2 -gpu swiftshader -no-window -no-audio \
    -no-boot-anim -no-snapshot-load -no-snapshot-save -no-metrics -no-location-ui \
    -camera-back none -camera-front none > "$HOME/emu.log" 2>&1 &
emu=$!
cleanup() {
    timeout 20 adb emu kill > /dev/null 2>&1 || kill "$emu" 2>/dev/null || true
    adb kill-server || true
}
trap cleanup EXIT
timeout 300 adb wait-for-device
for i in {1..120}; do
    [[ "$(adb shell getprop sys.boot_completed)" == 1 ]] && break
    sleep 3
done
[[ "$(adb shell getprop sys.boot_completed)" == 1 ]]
adb shell cmd connectivity airplane-mode enable
adb shell svc wifi disable
adb shell svc data disable
sleep 3
adb shell input keyevent KEYCODE_WAKEUP
adb shell wm dismiss-keyguard
"$rea" inspect-adb-device "$serial" --json > "$HOME/device.json"
adb shell getprop ro.product.cpu.abilist | grep -q arm64-v8a
adb shell getprop ro.dalvik.vm.native.bridge > "$HOME/bridge.txt"
adb shell dumpsys SurfaceFlinger > "$HOME/graphics.txt"
adb shell dumpsys connectivity | grep 'Active default network: none'
[[ "$(adb shell settings get global airplane_mode_on)" == 1 ]]
[[ -z "$(adb shell pm list packages "$pkg")" ]]
adb shell dumpsys input > "$HOME/input.txt"
adb emu avd snapshot save system_default > "$HOME/save.txt"
adb emu avd snapshot list | grep system_default
adb install-multiple artifacts/zombie.survival.craft.z.apk artifacts/config.arm64_v8a.apk \
    artifacts/UnityDataAssetPack.apk > "$HOME/install.log" 2>&1
grep -q Success "$HOME/install.log"
bash scripts/m2_trace.sh cold
"$rea" stop-adb-app "$serial" "$pkg" --json > "$HOME/stop.json"
if adb shell pidof "$pkg"; then echo "Processo ainda ativo"; exit 1; fi
bash scripts/m2_trace.sh restart
adb shell wm size 900x1600
sleep 6
adb exec-out screencap -p > "$HOME/restart/resized.png"
adb shell wm size reset
sleep 5
adb exec-out screencap -p > "$HOME/restart/reset.png"
if [[ "${M2_INTERACTIVE:-0}" == 1 ]]; then
    # As coordenadas valem apenas para a tela de erro observada em 1280 × 720.
    for source in keyboard mouse touchscreen; do
        frame="$HOME/restart/before-$source.png"
        adb exec-out screencap -p > "$frame"
        echo "Verifique o diálogo de conexão e a posição de Fechar em $frame"
        read -r -p "Digite $source para testar esta entrada ou Enter para encerrar. " choice
        [[ "$choice" == "$source" ]] || break
        adb shell dumpsys window | grep mCurrentFocus | grep -F "$pkg/"
        adb exec-out screencap -p | cmp -s "$frame" - || break
        if [[ "$source" == keyboard ]]; then
            adb shell input keyboard keyevent KEYCODE_TAB
        else
            adb shell input "$source" tap 789 459
        fi
        sleep 5
        adb exec-out screencap -p > "$HOME/restart/after-$source.png"
    done
    sleep 60
    adb exec-out screencap -p > "$HOME/restart/final.png"
fi
adb shell dumpsys connectivity | grep 'Active default network: none'
adb emu avd snapshot load system_default > "$HOME/restore.txt"
timeout 180 adb wait-for-device
sleep 5
[[ "$(adb shell getprop sys.boot_completed)" == 1 ]]
adb shell pm list packages > "$HOME/restored.txt"
grep -q '^package:android$' "$HOME/restored.txt"
if grep -Fxq "package:$pkg" "$HOME/restored.txt"; then exit 1; fi
[[ "$(adb shell settings get global airplane_mode_on)" == 1 ]]
adb shell dumpsys connectivity | grep 'Active default network: none'
echo "Estado anterior à instalação restaurado"
for run in cold restart; do
    if [[ -f "$HOME/$run/incomplete" ]]; then
        echo "Sem evidência suficiente de início em $run" >&2
        exit 1
    fi
done
