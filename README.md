# College Parent Caller

Keypad-only parent announcements from **Vidyavardhaka College of Engineering, Mysuru**. The assistant speaks; parents select options using their phone keypad.

The current flow is **1 English / 2 Kannada / 3 Hindi**, parent confirmation, then **1 all marks / 2 attendance / 3 upcoming SAP date**, followed by **1 replay / 2 exit / 3 main menu** and mentor contact details. Faculty upload up to 15 student records at `http://127.0.0.1:8113/faculty`. The [faculty CSV](data/faculty_students_template.csv) supplies one sequential call per row. Faculty enter English text; upload adds Hindi and Kannada phonetic spellings to the saved active CSV. Sarvam AI provides speech after each developer saves their own API key locally. Speech recognition and model interpretation are disabled in this mode. The previous conversational mode remains optional.

## Set up on another computer

Clone the repository:

```powershell
git clone https://github.com/mohdayaan56/college-parent-caller.git
cd college-parent-caller
```

Start Docker Desktop with Linux containers and WSL 2. Windows x64, 16 GB RAM and sufficient free disk space are required. For an NVIDIA GPU with at least 10 GiB VRAM:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1 -Action Check -Profile gpu -Online
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1 -Action Install -Profile gpu
```

For an 8 GB RTX 4060, append `-AllowLowVram` to both commands. This permits a trial; installation still checks CUDA and available resources. Use `-Profile cpu` for a computer without a suitable NVIDIA GPU. Installation downloads models and generates separate credentials on that computer; it does not place calls.

See [TEAM_SETUP.md](TEAM_SETUP.md) for the current keypad-only Sarvam setup, including Docker, local SIP preview, CSV upload and the optional paired Android route. [SETUP_GUIDE.md](SETUP_GUIDE.md) describes the older conversational baseline; its model downloads are not needed to understand the current call flow.

## Computer call demo

For the paired Android SIM route, startup commands, Docker socket recovery and live keypad test results, see [MOBILE_PHONE_CALLS.md](MOBILE_PHONE_CALLS.md).

For outbound calls to mobile phones through Twilio and receiver keypad events, see [TWILIO_SETUP.md](TWILIO_SETUP.md). The custom announcement flow requires an upgraded Twilio account, a voice-capable caller number, and a public HTTPS endpoint.

[LOCAL_SIP_DEMO.md](LOCAL_SIP_DEMO.md) describes the existing Windows MicroSIP demo. On a new computer, install a softphone and configure the generated local SIP account first. The convenience script expects portable MicroSIP at `runtime/deployment/demo-softphone/MicroSIP.exe` and the local `PJSIP/zoiper1` route. The executable and its account configuration are deliberately not in Git.

Once configured:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-LocalSipDemo.ps1
```

Answer in MicroSIP, press 1 for English, 2 for Kannada or 3 for Hindi, then press 1 to confirm you are the named student's parent. Select 1 for marks, 2 for attendance or 3 for SAP. Local SIP rings a computer softphone. The paired Android route can place cellular calls and delivered live keypad events in the controlled test; use its commands in MOBILE_PHONE_CALLS.md for phone calls.

## Development

Source lives in `app/`, inference and setup tools in `scripts/`, container definitions in `deploy/` and `asterisk/`, and regression tests in `tests/`. Use the fictional sample `data/students.example.csv`; keep actual student records in the ignored runtime directory.

After installation, run the regression tests inside the caller container:

```powershell
docker exec college-parent-portable-caller-1 mkdir -p /tmp/project-tests/tests
docker cp tests/. college-parent-portable-caller-1:/tmp/project-tests/tests/
docker exec -e PYTHONPATH=/tmp/project-tests:/workspace -e OLLAMA_ENABLED=false -e LANGUAGE_MENU_KEYPAD_ONLY=false college-parent-portable-caller-1 python -m unittest discover -s /tmp/project-tests/tests -q
```

The actual model evaluation is described in [RECORD_QA_UPGRADE.md](RECORD_QA_UPGRADE.md); its development corpus does not establish universal 99% accuracy. [NATIVE_AUDIO_TEST.md](NATIVE_AUDIO_TEST.md) covers automated audio calls, and [NUMBER_SPEECH_FIX.md](NUMBER_SPEECH_FIX.md) covers whole-number pronunciation.

For team changes, pull first, create a branch, commit, push and open a pull request:

```powershell
git pull --ff-only
git switch -c feature/my-change
# Edit and verify your changes.
git add app scripts tests
git commit -m "Describe the change"
git push -u origin feature/my-change
```

Git excludes downloaded models, virtual environments, generated deployment files, credentials, real student CSVs, certificates, recordings and local softphone state. Each developer installs their own dependencies and generates their own secrets. Do not commit these local files.
