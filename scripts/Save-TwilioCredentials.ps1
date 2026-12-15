[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$file = Join-Path $root 'runtime/deployment/twilio-credentials.json'
$accountSid = (Read-Host 'Twilio Account SID (AC...)').Trim()
$authToken = Read-Host 'Twilio Auth Token (hidden)' -AsSecureString
$fromNumber = (Read-Host 'Twilio voice caller number in E.164 format (for example +19995550150)').Trim()
if ($accountSid -notmatch '^AC[a-fA-F0-9]{32}$') { throw 'Enter a valid Twilio Account SID.' }
if ($authToken.Length -eq 0) { throw 'Twilio Auth Token is required.' }
if ($fromNumber -notmatch '^\+[1-9][0-9]{7,14}$') { throw 'Caller number must use E.164 format, for example +19995550150.' }
$content = [ordered]@{
    account_sid = $accountSid
    auth_token_dpapi = ConvertFrom-SecureString $authToken
    from_number = $fromNumber
} | ConvertTo-Json
[IO.File]::WriteAllText($file, $content, [Text.UTF8Encoding]::new($false))
Write-Host 'Twilio credentials saved encrypted for this Windows user in ignored runtime/deployment/twilio-credentials.json.'
Write-Host 'No call placed.'
