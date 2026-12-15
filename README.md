# College Parent Caller

College Parent Caller delivers student updates from **Vidyavardhaka College of Engineering, Mysuru** over a phone call. Faculty upload a CSV; the receiver uses the phone keypad to choose a language and hear marks, attendance, or the upcoming SAP date. Only the assistant speaks. The current path uses fixed scripts and **Sarvam AI Bulbul v3** for English, Kannada, and Hindi speech.

## Current call flow

| Step | Receiver choice | Result |
| --- | --- | --- |
| Language | 1 English, 2 Kannada, 3 Hindi | Selects a fixed script and TTS language |
| Parent confirmation | 1 confirm, 2 wrong number | Academic details are withheld on a wrong-number response |
| Main menu | 1 all subject marks, 2 attendance, 3 upcoming SAP date | Announces values from the selected CSV row |
| After an announcement | 1 replay, 2 exit, 3 main menu | Exit includes the mentor contact when available |

Invalid or missing keypad input is retried up to three times. The caller handles one student row per call, in CSV order, and waits for the call to end before dialing the next. It can call the same parent number for two different student rows. The scripted mode does **not** transcribe parent speech or send their replies to an LLM.

## Data and speech

- Faculty can upload **1–15 student rows** using the [English-only CSV template](data/faculty_students_template.csv). Its two records and phone numbers are fictional; replace them before a real campaign.
- Each row contains student and parent details, subject marks, attendance, SAP date/time/venue, and mentor contact. Subject columns can vary; total and percentage are calculated from all available subject marks.
- Upload validates the entire file before replacing the active CSV at `runtime/deployment/students.csv`. A failed upload leaves the previous file intact. Uploading does **not** dial or prepare speech.
- Python uses the local IndicXlit transliteration model to add Hindi and Kannada script columns for names and SAP time/venue to the saved active CSV. The teacher's English source file is unchanged. Transliteration is phonetic and can require pronunciation review.
- During a call, Sarvam Bulbul v3 speaks the selected fixed template filled with that row's data. Asterisk controls the call and keypad events. The tested mobile path uses BlueZ Bluetooth hands-free audio and a paired Android phone's SIM; a local SIP softphone provides a computer-only test path.

The detailed CSV fields, exact messages, missing-data behavior, and menu transitions are in [FACULTY_ANNOUNCEMENTS.md](FACULTY_ANNOUNCEMENTS.md).

## Set up from a fresh clone

Read [TEAM_SETUP.md](TEAM_SETUP.md) for the complete procedure. The installer entry point is Windows x64 with Docker Desktop using Linux containers and WSL 2. It checks for at least 16 GB system RAM and 8 GB available Docker memory. The initial installer also downloads models for the optional older conversational pipeline, so allow time and disk space even if you only use scripted Sarvam calls.

```powershell
git clone https://github.com/mohdayaan56/college-parent-caller.git
cd college-parent-caller
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1 -Action Check -Profile cpu -Online
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1 -Action Install -Profile cpu
docker exec college-parent-portable-caller-1 python -m scripts.configure_scripted_ivr
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Save-SarvamCredentials.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Enable-SarvamTts.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Install-NameTransliteration.ps1
```

The Sarvam key prompt is hidden and saves an encrypted local copy. These setup commands place **no phone calls**. An NVIDIA GPU is optional for the current scripted Sarvam path. The older GPU pipeline can be installed with `-Profile gpu`; an 8 GB RTX 4060 requires `-AllowLowVram`. See [SETUP_GUIDE.md](SETUP_GUIDE.md) for the older pipeline and its resource checks.

## Upload, preview, and call

1. Start services without dialing:

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-ProjectServices.ps1
   ```

2. Open `http://127.0.0.1:8113/faculty`, enter the locally generated admin token from `runtime/deployment/credentials.json`, and upload a completed UTF-8 CSV. The command-line alternative is:

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Upload-FacultyCsv.ps1 -CsvPath 'C:\path\to\students.csv' -DateFormat day_first
   ```

3. Preview the active CSV and call order. This does **not** dial:

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-BluetoothCampaign.ps1
   ```

4. After configuring and checking the paired phone route, the following command places **real cellular calls**, one row at a time:

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-BluetoothCampaign.ps1 -Execute
   ```

The Android route needs a local SIM, Bluetooth adapter, pairing record, and `CollegePhoneGateway` WSL setup. The provided gateway scripts contain checks for the adapter used in development; a different computer may need hardware-specific setup. Follow [MOBILE_PHONE_CALLS.md](MOBILE_PHONE_CALLS.md) and verify audio and receiver keypad input on one controlled call before a batch. For a computer-only demo, follow [LOCAL_SIP_DEMO.md](LOCAL_SIP_DEMO.md). The optional older Twilio route has a separate [guide](TWILIO_SETUP.md); it is not required for Android Bluetooth calls.

## Repository map

| Path | Purpose |
| --- | --- |
| `app/` | Faculty upload, CSV validation, scripted IVR, campaign state, TTS, Asterisk integration |
| `scripts/` | Installation helpers, phone gateway, preview, campaign, and local demo commands |
| `deploy/` | Caller Dockerfiles, pinned Python dependencies, model lock, SIP example |
| `asterisk/` | PBX Dockerfiles and Bluetooth gateway source |
| `data/` | Fictional CSV examples only |
| `tests/` | Automated regression tests and synthetic fixtures |

`runtime/`, `.env`, downloaded models, generated Docker configuration, pairing records, and recordings are gitignored. This repository is public. Keep real student CSVs in the ignored runtime directory or another protected local location; each teammate creates their own installation state and credentials.

## Tests and development

With the Python dependencies installed locally, run:

```powershell
python -m unittest discover -s tests -q
```

The last source handoff passed **204 automated tests** on the development PC. The tests cover code behavior; they do not establish live-call success or latency on a new phone/network. [TEAM_SETUP.md](TEAM_SETUP.md) includes the container test command. The earlier conversational pipeline and its evaluation notes remain in [RECORD_QA_UPGRADE.md](RECORD_QA_UPGRADE.md), [NATIVE_AUDIO_TEST.md](NATIVE_AUDIO_TEST.md), and [NUMBER_SPEECH_FIX.md](NUMBER_SPEECH_FIX.md).

For team changes, pull the latest `main`, work on a branch, run the relevant tests, then open a pull request. Do not commit files from the ignored runtime directory.
