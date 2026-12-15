# Faculty announcements: current call flow

This keypad-only mode replaces the earlier spoken Q&A by default. Only the assistant speaks. Parent audio is not recorded, transcribed or sent to a model. A keypad press selects the next scripted message.

## Exact sequence

1. "Hello. We are calling from Vidyavardhaka College of Engineering, Mysuru. Press 1 for English. ಕನ್ನಡಕ್ಕಾಗಿ 2 ಅನ್ನು ಒತ್ತಿ. हिंदी के लिए 3 दबाइए।"
2. In the selected language: "Are we speaking with the parents of {student_name}? Press 1 to confirm, or press 2 if this is the wrong number."
3. "Press 1 to hear all subject marks. Press 2 for attendance. Press 3 to know the upcoming SAP date."
4. Play the selected announcement using that student's CSV fields.
5. "To listen to this message once again, press 1. To exit, press 2. To return to the main menu, press 3."
6. On exit: "For other details about {student_name}, please contact mentor {mentor_name}, on {mentor_phone}. Thank you. Goodbye."

The identity, topic, replay and closing scripts also have Kannada and Hindi versions in `app/scripted_ivr.py`. After a topic, press 1 to replay it, 2 to exit, or 3 to return to the main menu and choose another topic. A wrong-number response ends the call without marks, attendance, SAP or mentor details. Three invalid/empty responses end the call. Confirmed parents hear mentor details before that automatic ending too. The CSV campaign handles multiple students on one number as separate calls in row order.

Replay repeats the selected category; option 3 returns to the topic menu for a different category. Speech and breathing cannot interrupt these announcements. Keypad choices work during prompts as well as afterward. The paired Android Bluetooth gateway carries the call audio, and its keypad tone detector handles receiver keypresses.

## Faculty CSV

Use `data/faculty_students_template.csv`. It contains **2 fictional example records** with nonworking demonstration numbers. Replace them with approved faculty data locally before any real campaign. The Bluetooth campaign reads one row per call in file order. Uploads accept 1–15 rows; the intended faculty batch is 10–15. Never commit real parent records to Git.

| Columns | Meaning |
| --- | --- |
| `parent_name`, `parent_phone` | Parent name and destination, preferably an international number including `+` |
| `student_id`, `student_name` | Unique student ID and spoken student name |
| `class`, `section` | Optional class/semester and section |
| `maths`, `science`, `english`, `computer` | Example subject mark columns; rename/add subject columns to match the curriculum, using numeric marks out of 100 |
| `attendance_percentage` | Percentage from 0 to 100, e.g. `87.5`; never enter `0.875` to mean 87.5% |
| `sap_date` | Upcoming SAP date; the Bluetooth campaign reads the current file as `DD/MM/YYYY` and speaks the month name |
| `sap_time`, `sap_venue` | Optional time and venue; use the wording to be spoken |
| `mentor_name`, `mentor_phone` | Faculty mentor and contact number |

Enter names, SAP time, and SAP venue in English only. On upload, Python fills Hindi and Kannada script columns for the parent name, student name, mentor name, SAP time, and SAP venue using the installed offline IndicXlit transliteration model. The active CSV stores both the original English text and generated columns; the file on the teacher's computer is not changed. A provided native-script value, if present in an older CSV, is preserved. This is phonetic transliteration, not translation: review names and venue wording if a particular pronunciation matters. Dates continue to be formatted by the existing call script.

Sarvam Bulbul v3 can supply English, Hindi and Kannada speech. Save the Sarvam API key locally, then prepare phone WAV files before dialing. The announcement text sent for synthesis includes the student's CSV details.

Do not add a separate total/percentage column: the assistant calculates these from all subject marks. All columns other than the recognized metadata columns are treated as subjects. Blank marks are omitted. A blank attendance, SAP date or mentor contact is announced as unavailable and flagged on upload. Past SAP dates are not described as upcoming. SAP is spoken as the supplied acronym; no expansion is assumed.

Save as **CSV UTF-8**. Keep phone columns as text in Excel so the leading `+` and full digits are retained. Upload validates the entire file before replacing the active CSV. An invalid upload leaves the existing data intact. A successful upload preserves a private backup next to the active CSV and never places calls. Campaigns already imported retain their original snapshots: import a new campaign to use a new upload.

## Upload and run locally

With the installed services running, open `http://127.0.0.1:8113/faculty`. Enter the locally generated `admin_token` from `runtime/deployment/credentials.json` as the faculty access key. Download the template, edit it and upload. The key is used only in request headers and is not saved in the browser.

Alternatively, this command reads the key locally without printing it:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Upload-FacultyCsv.ps1 -CsvPath 'C:\path\to\completed-students.csv'
```

On an existing installation, enable the new settings once and recreate only the caller when no call is active:

```powershell
docker exec college-parent-portable-caller-1 python -m scripts.configure_scripted_ivr
docker compose -p college-parent-portable -f .\runtime\deployment\compose.json up -d --no-deps caller
```

Then start the local computer call:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-LocalSipDemo.ps1
```

This demo command uses `student_id=demo-001`. Keep that ID for a controlled local demo. For a faculty campaign, preview/import the uploaded active CSV and dispatch sequential calls:

```powershell
docker exec college-parent-portable-caller-1 python -m app.campaign preview /workspace/runtime/deployment/students.csv
docker exec college-parent-portable-caller-1 python -m app.campaign import /workspace/runtime/deployment/students.csv --name faculty-announcements
# Replace CAMPAIGN_ID with the returned ID. This next command places calls.
docker exec college-parent-portable-caller-1 python -m app.campaign run CAMPAIGN_ID --execute --limit 15
```

For a paired Android phone with its own active SIM, create an API key at [Sarvam key management](https://indus.sarvam.ai/key-management), save it once at the hidden PowerShell prompt, enable Sarvam, then preview the exact faculty CSV:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Save-SarvamCredentials.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Enable-SarvamTts.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-ProjectServices.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-BluetoothCampaign.ps1
```

For later key changes, use `scripts/Update-SarvamCredentials.ps1`. It prompts for the replacement key without displaying it and restarts the caller. After reconnecting the paired phone following a checkout or restart, use `scripts/Setup-PhoneCalling.ps1 -SimNumber <YOUR_SIM_IN_E164> -ConnectOnly`. Replace the placeholder with the actual SIM number, including country code. This checks the USB adapter and hands-free connection without requiring a student row or placing a call. The current Bluetooth bootstrap expects the tested MediaTek USB adapter; another computer may need adapter-specific setup. If the phone reports an incorrect PIN, forget College Caller on the phone and pair it again before retrying.

To hear the first student's identity prompt in each language, run this optional audio check after enabling Sarvam. It sends three short TTS requests and saves both 16 kHz and phone 8 kHz WAV files under `runtime/deployment/sarvam-samples`:

```powershell
docker exec college-parent-portable-caller-1 python -m scripts.test_sarvam_tts
```

Uploading a new CSV only validates and saves its records. No speech generation or separate preparation command is required. After checking the preview, this command places the calls sequentially through the paired phone. It waits for each call to end before dialing the next CSV row:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-BluetoothCampaign.ps1 -Execute
```

The CSV supplies the destination number, student facts and mentor contact for each call. The English, Kannada and Hindi script wording is fixed in `app/scripted_ivr.py`. Sarvam generates speech for the chosen language and current student's details during the call; repeated text may be reused from the audio cache. The receiver chooses a language with 1, 2 or 3. The `-Execute` command makes real cellular calls from the paired SIM; the preview command makes none.

The legacy conversational code remains available through `SCRIPTED_IVR_ENABLED=false`; the current default and local deployment use the new scripted flow.
