# A connection that delivers parent keypad input

## Current status

The paired iPhone can place calls and carry Bluetooth call audio. The receiver's held-2 test did not advance the menu. The application received 4,216 incoming RTP packets and no digit/tone candidates. A subsequent input-side Bluetooth probe received 11,873 SCO packets and found no tone candidates before Asterisk's filter. No voice recording was saved. The independent local gateway-to-caller RTP test recognized synthetic 1, 2 and 3.

The existing Bluetooth route is therefore not verified for keypad menus. Changing the menu mapping or lowering recognition thresholds does not supply a missing keypad signal. Parent batches have not been started.

## Required external connection

**To retain the mobile SIM as the calling line:** use a SIM-to-SIP cellular voice gateway. The SIM is installed in that gateway, which replaces the iPhone as the call-making device. Require voice support for the SIM's actual network (including VoLTE when needed), an Asterisk-compatible SIP interface, and delivery of incoming receiver DTMF as RFC 4733/RFC 2833 or SIP INFO. Confirm both inbound keypad delivery and the SIM/operator combination with the supplier. A USB data modem or Bluetooth pairing alone does not establish those capabilities.

**Alternatively:** obtain a college PBX or SIP trunk account that permits outbound calls to parents' mobile numbers and forwards receiver DTMF. The service must authorize the outbound caller ID. Entering a mobile number in a configuration file does not make a SIP service originate calls through that SIM.

No gateway or SIP/PBX account is currently available, so live parent calling with the requested keypad flow cannot yet be activated. The computer softphone remains a separate local test path.

## Configuration to supply locally

For a gateway: model, LAN IP/port, SIP authentication or permitted IP rules, dialing format, voice codecs, DTMF mode and configured SIM channel. For a provider: server, port/transport, username, password location, registration requirements, authorized caller ID and dial format. Keep passwords in ignored runtime files, not chat.

The existing `deploy/sip-provider.example.conf` is the starting template. Save a filled copy to `runtime/deployment/asterisk/provider.conf`. It uses `dtmf_mode=rfc4733` and `direct_media=no`; adapt the remaining settings to the actual gateway/provider before activation. The eventual caller route will use PJSIP through the Docker PBX instead of Mobile through the Bluetooth PBX.

References: [Asterisk PJSIP DTMF modes](https://docs.asterisk.org/Asterisk_20_Documentation/API_Documentation/Module_Configuration/res_pjsip/#dtmf_mode); [manufacturer example of cellular/SIP gateways and DTMF options](https://www.dinstar.com/WEB/files/15278/2018-09-06/UC2000-VE%26VF%26VG_GSM%20_LTE_VoIP_Gateway_User_Manual.pdf). These describe interfaces, not confirmation that a particular unit is compatible with the user's SIM/operator.

## Commands available now

Start the installed project services without dialing:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-ProjectServices.ps1
```

Do not use the existing Bluetooth demo or campaign command as evidence of working keypad delivery. After an actual gateway/account is connected, verify registration/endpoint reachability, real caller ID, audio and receiver keys 1/2/3 on one controlled call before activating a parent batch. The call script and menus remain unchanged.

## Docker popup

Docker Desktop itself fails when Windows cannot remove its stale `dockerInference` or secrets-engine socket during startup. Earlier folder cleanup only restored the next startup. `Start-ProjectServices.ps1` now checks engine availability, preserves stale IPC folders using native directory renames while Docker is stopped, restarts Docker and waits for readiness. This recovery was used successfully during the phone tests. It does not factory-reset Docker or delete its models/data; the underlying Windows socket-cleanup issue has not been established as permanently fixed.
