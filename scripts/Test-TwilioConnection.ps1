[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$file = Join-Path $root 'runtime/deployment/twilio-credentials.json'
if (-not (Test-Path -LiteralPath $file)) { throw 'Run scripts/Save-TwilioCredentials.ps1 first.' }
$credentials = Get-Content -LiteralPath $file -Raw | ConvertFrom-Json
$secureToken = ConvertTo-SecureString $credentials.auth_token_dpapi
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureToken)
try {
    $plainToken = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
    $pair = $credentials.account_sid + ':' + $plainToken
    $authorization = 'Basic ' + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes($pair))
    $url = 'https://api.twilio.com/2010-04-01/Accounts/' + $credentials.account_sid + '.json'
    $account = Invoke-RestMethod -Method Get -Uri $url -Headers @{Authorization=$authorization} -TimeoutSec 20
    Write-Host ('Twilio authenticated; status=' + $account.status + '; type=' + $account.type + '. No call placed.')
    if ($account.type -eq 'Trial') { Write-Warning 'Custom outbound IVR calls are unavailable until the account upgrade finishes.' }
} finally {
    if ($bstr -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }
    $plainToken = $null
    $pair = $null
    $authorization = $null
}
