#!/bin/sh
# Keep the dedicated WSL Bluetooth adapter powered while the gateway runs.
set -eu
adapter_address=$1
while :; do
    adapter=$(hciconfig -a | awk -v target="$adapter_address" '/^hci[0-9]+:/ {name=$1; sub(/:/,"",name)} /BD Address:/ {if ($3==target) {print name; exit}}')
    if test -n "$adapter"; then
        hciconfig "$adapter" up >/dev/null 2>&1 || :
        if bluetoothctl show 2>/dev/null | grep -q 'Powered: no'; then
            timeout 5 bluetoothctl power on >/dev/null 2>&1 || :
        fi
    fi
    sleep 15
done
