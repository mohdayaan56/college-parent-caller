param([Parameter(Mandatory=$true)][ValidatePattern('^\+[1-9][0-9]{7,14}$')][string]$ExpectedNumber, [string]$StudentId='')

$ErrorActionPreference = 'Stop'
$demoRoot = Split-Path -Parent $PSScriptRoot
if (-not $StudentId) {
    $phoneTarget = Get-Content (Join-Path $demoRoot 'runtime/deployment/bluetooth/call-target.json') -Raw | ConvertFrom-Json
    $StudentId = $phoneTarget.student_id
}
if (-not $StudentId) { throw 'Select a student record using Setup-PhoneCalling.ps1 first.' }
$activeRoute = (& docker exec college-parent-portable-caller-1 python -c "from app.config import settings; print(settings.outbound_channel_driver)") -join "`n"
if ($LASTEXITCODE -ne 0 -or $activeRoute.Trim() -ne 'mobile') {
    throw 'The caller is not using the phone gateway. For local SIP use scripts/Run-LocalSipDemo.ps1.'
}
$demoStudent = Import-Csv (Join-Path $demoRoot 'runtime/deployment/students.csv') |
    Where-Object { $_.student_id -eq $StudentId }
$csvPhone = $demoStudent.parent_phone
if ($csvPhone -match '^\d{10}$') { $csvPhone = '+91'+$csvPhone }
if (@($demoStudent).Count -ne 1 -or $csvPhone -ne $ExpectedNumber) {
    throw "Demo record must point to $ExpectedNumber. Check students.csv before calling."
}
$demoDevice = (& wsl -d CollegePhoneGateway -- asterisk -rx 'mobile show devices') -join "`n"
if ($LASTEXITCODE -ne 0 -or $demoDevice -notmatch '(?m)^simphone\s+.*\sYes\s+Free\s') {
    throw 'The paired phone is not connected and Free. Start the gateway/profile or finish the active call first.'
}
Invoke-RestMethod -Uri 'http://127.0.0.1:8113/health' | Out-Null
$demoCredentials = Get-Content (Join-Path $demoRoot 'runtime/deployment/credentials.json') -Raw | ConvertFrom-Json
$demoHeaders = @{'X-Admin-Token' = $demoCredentials.admin_token}
$demoBody = @{ student_id = $StudentId } | ConvertTo-Json -Compress
Write-Host "Placing a real cellular demo call through the paired phone to $ExpectedNumber..."
$demoCall = Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8113/calls/originate' -Headers $demoHeaders -ContentType 'application/json' -Body $demoBody
$demoCall | ConvertTo-Json -Depth 8 | Set-Content (Join-Path $demoRoot 'runtime/deployment/bluetooth/latest-call.json')
$demoCall | Select-Object session_id,phone,@{n='channel_id';e={$_.channel.id}}
