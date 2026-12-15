#!/bin/sh
# Start the existing paired-phone gateway. No pairing, dialing or audio recording.
set -eu
phone=$1
project=$2
adapter_address=00:41:0E:E7:8A:18
adapter=$(hciconfig -a | awk -v target="$adapter_address" '/^hci[0-9]+:/ {name=$1; sub(/:/,"",name)} /BD Address:/ {if ($3==target) {print name; exit}}')
test -n "$adapter" || { echo 'Dedicated Bluetooth adapter is not attached to WSL' >&2; exit 1; }
if ! pidof bluetoothd >/dev/null; then
    nohup "$(command -v bluetoothd)" -C -E -n >/var/log/college-bluetooth.log 2>&1 </dev/null &
fi
sleep 2
hciconfig "$adapter" up
hciconfig "$adapter" voice 0x0060
timeout 5 bluetoothctl power on >/dev/null
timeout 5 bluetoothctl system-alias 'College Caller' >/dev/null
if ! pgrep -f "^sh .*/scripts/keep_phone_bluetooth_on.sh $adapter_address$" >/dev/null; then
    pkill -f '^sh .*/scripts/keep_phone_bluetooth_on.sh' || :
    nohup sh "$project/scripts/keep_phone_bluetooth_on.sh" "$adapter_address" >/var/log/college-bluetooth-keepalive.log 2>&1 </dev/null &
fi
if ! pidof asterisk >/dev/null; then asterisk; fi
if ! pgrep -f "^python3 .*/scripts/phone_hfp_profile.py --phone $phone --adapter $adapter$" >/dev/null; then
    pkill -f '^python3 .*/scripts/phone_hfp_profile.py --phone' || :
    nohup python3 "$project/scripts/phone_hfp_profile.py" --phone "$phone" --adapter "$adapter" >/var/log/college-hfp.log 2>&1 </dev/null &
fi
sleep 3
asterisk -rx 'mobile show devices'
