# Team setup: current keypad-only caller

This repository is public source code. It does not contain the owner's live student data, API keys, pairing records, downloaded models, Docker-generated `runtime/deployment/compose.json`, or phone credentials. Each developer creates those files locally. The default product flow is a one-way English/Kannada/Hindi keypad menu; the older conversational pipeline in `SETUP_GUIDE.md` is optional.

## 1. Clone and install

On a Windows x64 computer, install Docker Desktop with the WSL 2 Linux backend. The portable installer checks for at least 16 GB system RAM and 8 GB available Docker memory. It downloads the baseline models and builds the caller and Asterisk images from `deploy/Dockerfile` and `asterisk/Dockerfile`. The Bluetooth gateway also has `asterisk/Dockerfile.bluetooth`. No real call is placed by installation.

```powershell
git clone https://github.com/mohdayaan56/college-parent-caller.git
cd college-parent-caller
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1 -Action Check -Profile cpu -Online
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1 -Action Install -Profile cpu
```

For an NVIDIA computer, use `-Profile gpu` instead. An 8 GB RTX 4060 requires `-AllowLowVram` on both commands and remains an experimental fit. See `SETUP_GUIDE.md` for prerequisites and troubleshooting. The baseline install is large because it also supports the optional earlier speech-recognition mode.

## 2. Select the current call mode

After installation, turn on the fixed keypad flow, save your own Sarvam key through the hidden prompt, and enable Sarvam TTS. Generated credentials stay in the ignored `runtime/deployment/` directory.

```powershell
docker exec college-parent-portable-caller-1 python -m scripts.configure_scripted_ivr
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Save-SarvamCredentials.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Enable-SarvamTts.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Install-NameTransliteration.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-ProjectServices.ps1
```

The last command starts or restarts the services and checks readiness; it does not dial. `Install-NameTransliteration.ps1` downloads the local IndicXlit model used when saving English-only faculty CSV uploads. If the model is missing, an upload fails without replacing the existing active CSV. `deploy/requirements.txt` pins the Python dependencies used in the images.

## 3. Prepare and inspect faculty data

Open `http://127.0.0.1:8113/faculty`. The access token is generated locally in `runtime/deployment/credentials.json`. Download the two-row fictional `data/faculty_students_template.csv`, replace it with approved records, and upload as UTF-8. Keep phone columns as text so the country code is retained. The upload validates every row, normalizes the selected SAP date format, and adds Hindi and Kannada phonetic spellings for names, SAP time and venue to the saved active CSV. It never places a call. The file on your computer remains English-only.

The command-line alternative also uploads without dialing:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Upload-FacultyCsv.ps1 -CsvPath 'C:\path\to\your-private-students.csv' -DateFormat day_first
```

Preview the row order before calling:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-BluetoothCampaign.ps1
```

The fictional numbers in the checked-in template are not intended for real calls. Store actual student CSVs only in the ignored runtime directory or another protected local location; do not commit them.

## 4. Test and call

Run the local scripted tests without a phone:

```powershell
docker exec college-parent-portable-caller-1 mkdir -p /tmp/project-tests/tests
docker cp tests/. college-parent-portable-caller-1:/tmp/project-tests/tests/
docker exec -e PYTHONPATH=/tmp/project-tests:/workspace college-parent-portable-caller-1 python -m unittest tests.test_scripted_ivr tests.test_campaign tests.test_sarvam_tts -q
```

For a computer softphone call, follow `LOCAL_SIP_DEMO.md`; the softphone executable and its account configuration are intentionally absent from Git. For an Android SIM call, follow `MOBILE_PHONE_CALLS.md`. That route was tested with a specific MediaTek USB Bluetooth adapter and `CollegePhoneGateway` WSL distribution. `Setup-PhoneCalling.ps1` checks those hardware details and will require adjustment on a different adapter or computer. Bluetooth pairing metadata is local. A successful local SIP test does not prove a new phone route is ready.

Only the following campaign command initiates calls, after the phone route is configured and an approved CSV has been previewed:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-BluetoothCampaign.ps1 -Execute
```

It dials one CSV row at a time and waits for the current call to end before the next. For current menu text, repeat/return behavior and the record fields, see `FACULTY_ANNOUNCEMENTS.md`. The optional Twilio route is documented separately in `TWILIO_SETUP.md`; it is not needed for the paired Android flow.
