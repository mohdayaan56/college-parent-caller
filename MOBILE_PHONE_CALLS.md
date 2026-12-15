# Calling through the paired phone

**Tested route:** an Infinix NOTE 30 5G Android phone was paired to College Caller and supplied the cellular call. Controlled calls delivered live keypad digits to Asterisk and advanced the menu. The earlier iPhone route did not deliver receiver keypad input; see [DTMF_CONNECTION_SETUP.md](DTMF_CONNECTION_SETUP.md) for that diagnostic history. SIM and receiving numbers are kept out of this public repository.

The Android phone supplies its SIM and makes the actual mobile call. College Caller carries the assistant's audio over Bluetooth. Set the intended SIM as the phone's default voice line. The SIM number saved by setup is an expectation; it does not override the carrier's caller ID.

Run from the project folder in PowerShell, with the paired phone nearby and Bluetooth on:

```powershell
# Replace the placeholders with your SIM number and an uploaded controlled test record. This does not dial.
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Setup-PhoneCalling.ps1 -SimNumber <YOUR_SIM_IN_E164> -StudentId <TEST_STUDENT_ID>

# This places one real call to the controlled test phone.
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-PhoneDemo.ps1 -ExpectedNumber <TEST_RECEIVER_IN_E164> -StudentId <TEST_STUDENT_ID>
```

Setup restores the verified WSL Bluetooth driver, attaches the shared MediaTek adapter, starts BlueZ/Asterisk and the selected paired Android phone's hands-free profile, selects the phone route and starts the caller. It requires `simphone` to be connected and free. Pairing metadata and the call target remain private under `runtime/deployment/bluetooth/`.

On the calling Android phone, keep **Phone calls** enabled for College Caller in Bluetooth settings. The receiving phone uses 1 English / 2 Kannada / 3 Hindi, then 1 to confirm parent / 2 wrong number, then 1 marks / 2 attendance / 3 SAP, then 1 replay / 2 exit / 3 main menu.

## Keypad status

On 6 November 2026, the Android route's controlled English call delivered `1`, `1`, `1`, `2`; the Kannada call delivered `2`, `1`, `1`, `2`; and the Hindi call delivered `3`, `1`, `3`, `2` as real PBX DTMF events. Playback started after each menu selection and each call ended normally. Receiver confirmation of audio clarity and spoken content is still pending. The old iPhone held-key test repeated the menu and delivered no digit events.

The mobile route now accepts both PBX digit events and audible in-band DTMF. Incoming audio is used only for tone detection; no speech recognition, model interpretation or recordings are used in scripted mode. `[PHONE KEYPAD]` logs contain packet/tone counters only. `check_bluetooth_keypad_live.py` can count incoming tones before Asterisk's filter using a bounded in-memory pipe, without writing recordings.

For a controlled single-call test, upload a test record with a receiving number you control first. For the faculty batch, use [Run-BluetoothCampaign.ps1](scripts/Run-BluetoothCampaign.ps1): its preview reads the uploaded active CSV when available, and `-Execute` dials one row at a time. Repeated destinations remain separate calls with their own student and parent prompts. The three language scripts are fixed templates; Sarvam speaks the selected script with each student's CSV details during the call. No audio preparation step is needed. See [the faculty instructions](FACULTY_ANNOUNCEMENTS.md) for automatic Hindi/Kannada transliteration.

## Excel dates

Uploads default to ISO `YYYY-MM-DD`. For day/month/year exports select **DD/MM/YYYY** on the faculty page, or:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Upload-FacultyCsv.ps1 -CsvPath C:\path\parents.csv -DateFormat day_first
```

Day-first `11/10/2026` is 11 October 2026 (`2026-10-11`). Expired dates are not announced as upcoming SAP dates. The controlled record has been normalized using the confirmed interpretation; the original faculty file is unchanged.

## Docker startup recovery

The recurring error is raised by Docker Desktop when it cannot remove its own leftover `Docker/run/dockerInference` or `docker-secrets-engine/engine.sock` communication socket. It occurs before the project starts.

`Start-ProjectServices.ps1`, called by phone setup, checks the Linux engine with a bounded process probe. If unavailable, it stops failed Docker startup, preserves only the stale socket directories using verified native directory renames and launches Docker again. It does not factory-reset Docker or delete models/container data. Scripted mode starts PBX, VITS and caller; it leaves STT and Ollama stopped to save memory. This is a repeatable recovery workaround, not proof of the underlying Windows socket-cleanup cause.

To start services without dialing:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-ProjectServices.ps1
```

Phone-call session/channel identifiers are saved locally in `runtime/deployment/bluetooth/latest-call.json`.
