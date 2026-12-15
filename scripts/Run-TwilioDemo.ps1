[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^https://[^\s]+$')][string]$PublicHttpsBase,
    [Parameter(Mandatory=$true)][ValidatePattern('^\+[1-9][0-9]{7,14}$')][string]$ExpectedNumber,
    [string]$StudentId = 'demo-001'
)

$ErrorActionPreference = 'Stop'
if ($PublicHttpsBase -notmatch '^https://[^/?#]+/?$') { throw 'PublicHttpsBase must be an HTTPS origin without a path or query.' }
$root = Split-Path -Parent $PSScriptRoot
$file = Join-Path $root 'runtime/deployment/twilio-credentials.json'
if (-not (Test-Path -LiteralPath $file)) { throw 'Run scripts/Save-TwilioCredentials.ps1 first.' }
$credentials = Get-Content -LiteralPath $file -Raw | ConvertFrom-Json
if ($credentials.from_number -match '^\+91') { throw 'Twilio calls to India require an international (non-Indian) caller number.' }
$rows = @(Import-Csv (Join-Path $root 'runtime/deployment/students.csv') | Where-Object { $_.student_id -eq $StudentId })
if ($rows.Count -ne 1) { throw 'StudentId must select exactly one active student record.' }
$csvPhone = $rows[0].parent_phone
if ($csvPhone -match '^\d{10}$') { $csvPhone = '+91' + $csvPhone }
if ($csvPhone -ne $ExpectedNumber) { throw 'ExpectedNumber does not match the selected student record. No call placed.' }
$secureToken = ConvertTo-SecureString $credentials.auth_token_dpapi
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureToken)
$armed = $null
$callAccepted = $false
try {
    $plainToken = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
    $pair = $credentials.account_sid + ':' + $plainToken
    $authorization = 'Basic ' + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes($pair))
    $accountUrl = 'https://api.twilio.com/2010-04-01/Accounts/' + $credentials.account_sid + '.json'
    $account = Invoke-RestMethod -Method Get -Uri $accountUrl -Headers @{Authorization=$authorization} -TimeoutSec 20
    if ($account.type -eq 'Trial') { throw 'Twilio account is still Trial. Finish the upgrade before running the custom IVR. No call placed.' }
    if ($account.status -ne 'active') { throw 'Twilio account is not active. No call placed.' }
    $adminCredentials = Get-Content (Join-Path $root 'runtime/deployment/credentials.json') -Raw | ConvertFrom-Json
    $adminHeaders = @{ 'X-Admin-Token' = $adminCredentials.admin_token }
    $health = Invoke-RestMethod -Uri 'http://127.0.0.1:8113/health' -TimeoutSec 5
    if (-not $health.ok -or -not $health.csv) { throw 'The caller service or CSV is not ready. No call placed.' }
    $prepareBody = @{student_id=$StudentId} | ConvertTo-Json -Compress
    Write-Host ('Preparing three-language announcement audio for ' + $StudentId + '...')
    Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8113/calls/prepare' -Headers $adminHeaders -ContentType 'application/json' -Body $prepareBody -TimeoutSec 600 | Out-Null
    $armBody = @{student_id=$StudentId;account_sid=$credentials.account_sid;auth_token=$plainToken;public_base=$PublicHttpsBase.TrimEnd('/')} | ConvertTo-Json -Compress
    $armed = Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8113/twilio/arm' -Headers $adminHeaders -ContentType 'application/json' -Body $armBody -TimeoutSec 20
    $url = 'https://api.twilio.com/2010-04-01/Accounts/' + $credentials.account_sid + '/Calls.json'
    Write-Host ('Requesting one Twilio call to ' + $ExpectedNumber + '...')
    $call = Invoke-RestMethod -Method Post -Uri $url -Headers @{Authorization=$authorization} -ContentType 'application/x-www-form-urlencoded' -Body @{
        To = $ExpectedNumber
        From = $credentials.from_number
        Url = $armed.url
        Method = 'POST'
        Record = 'false'
    } -TimeoutSec 30
    $callAccepted = $true
    Write-Host ('Twilio accepted call. Call SID: ' + $call.sid)
} catch {
    if ($armed -and -not $callAccepted) {
        try {
            Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8113/twilio/cancel' -Headers $adminHeaders -ContentType 'application/json' -Body (@{token=$armed.token} | ConvertTo-Json -Compress) -TimeoutSec 5 | Out-Null
        } catch { }
    }
    throw
} finally {
    if ($bstr -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }
    $plainToken = $null
    $pair = $null
    $authorization = $null
    $armBody = $null
}
