# Optional Twilio phone calls (legacy route)

The call says **1 English, 2 Kannada, 3 Hindi**, asks the parent to confirm identity, offers **1 all marks, 2 attendance, 3 SAP date**, then **1 replay, 2 exit**. Twilio `<Gather>` delivers each receiver keypad press to this project's signed callback; `<Play>` serves the project's prepared 8 kHz WAV audio. Speech input is disabled in this announcement mode.

The previous trial call proved that Twilio reached the phone and captured keypad `2`. The trial account rejected custom outbound call instructions. Finish upgrading the account before running the project demo. The account check script places no call.

## One-time setup

In the Twilio Console, find the **Account SID**, **Auth Token**, and a **voice-capable Twilio number** (or an eligible verified outgoing caller ID). Calls to India must originate from an international, non-Indian number. Keep the Auth Token out of chat and Git.

In **Voice → Settings → Geo permissions**, enable calling to **India** for the low-risk ranges and save. Use the page's phone number permission check if a particular destination is blocked. You do not need to configure an inbound webhook on the Twilio number: `Run-TwilioDemo.ps1` supplies the HTTPS call URL when it creates the outbound call.

From PowerShell in this project directory:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Save-TwilioCredentials.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Test-TwilioConnection.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-ProjectServices.ps1
```

The save script encrypts the Auth Token for the current Windows user in ignored `runtime/deployment/twilio-credentials.json`. `Test-TwilioConnection.ps1` should report an active account whose type is no longer `Trial`.

Twilio needs a public HTTPS URL for its signed callbacks and the prepared audio. This computer has `ngrok` installed. After configuring an ngrok authtoken locally following [ngrok's Windows instructions](https://ngrok.com/download/windows), keep a second PowerShell window open with:

```powershell
ngrok http 8113
```

Copy the **HTTPS forwarding origin** shown by ngrok, for example `https://example.ngrok-free.dev`. Do not include a path. Keep the tunnel running for the entire call. The public audio URL contains a random per-call token and expires after 30 minutes; Twilio webhook requests must also pass signature validation.

## One controlled call

Check the active `runtime/deployment/students.csv` record first. The demo command requires the exact number in that record, so it cannot silently dial another person.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-TwilioDemo.ps1 -StudentId <TEST_STUDENT_ID> -ExpectedNumber <TEST_RECEIVER_IN_E164> -PublicHttpsBase https://YOUR-NGROK-HOST
```

The script verifies the Twilio account is upgraded and active, prepares all language audio, registers one signed IVR session, and places one call. If account checks, service checks or number matching fail, it places no call. The receiver should press **1, 2 or 3** during the opening prompt. Each stage accepts one digit and advances immediately; silence is retried up to three times by the existing announcement logic.

For a computer-only test, use `scripts/Run-LocalSipDemo.ps1` instead. The current preferred mobile route is the paired Android phone described in `MOBILE_PHONE_CALLS.md`; it delivered receiver keypad events in controlled tests.
