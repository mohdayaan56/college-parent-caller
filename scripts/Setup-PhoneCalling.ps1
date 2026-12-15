[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^\+[1-9][0-9]{7,14}$')][string]$SimNumber,
    [string]$StudentId='demo-001',
    [switch]$ConnectOnly,
    [ValidatePattern('^[0-9]+-[0-9]+$')][string]$BusId='1-5'
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$gateway=Get-Content (Join-Path $root 'runtime/deployment/bluetooth/gateway.json') -Raw | ConvertFrom-Json
if ($gateway.phone -notmatch '^(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$') { throw 'Invalid saved phone Bluetooth address' }
if (-not $ConnectOnly) {
    $student=@(Import-Csv (Join-Path $root 'runtime/deployment/students.csv') | Where-Object { $_.student_id -eq $StudentId })
    if ($student.Count -ne 1) { throw "Expected one CSV record for $StudentId" }
    if ($student[0].parent_phone -eq $SimNumber) { throw 'The receiver must be different from the calling SIM' }
}
$convertedRoot=& wsl -d CollegePhoneGateway -u root -- wslpath -a $root.Replace('\','/')
if ($LASTEXITCODE -ne 0 -or -not $convertedRoot) { throw 'Phone gateway WSL distribution is unavailable' }
$linuxRoot=($convertedRoot -join '').Trim()
& wsl -d CollegePhoneGateway -u root -- sh "$linuxRoot/scripts/phone_bluetooth_bootstrap.sh"
if ($LASTEXITCODE -ne 0) { throw 'Bluetooth driver compatibility check failed' }
$usbState=(& usbipd list) -join "`n"
if ($usbState -notmatch "(?m)^$([regex]::Escape($BusId))\s+0489:e0f2\s+") { throw 'Expected MediaTek phone adapter not found at this USB bus ID' }
$adapterPresent=$false
for ($attempt=0; $attempt -lt 3; $attempt++) {
    $adapterAddress=(& wsl -d CollegePhoneGateway -u root -- sh -c "hciconfig -a | grep -i 'BD Address: 00:41:0E:E7:8A:18'") -join "`n"
    if ($adapterAddress) { $adapterPresent=$true; break }
    $usbState=(& usbipd list) -join "`n"
    if ($usbState -match "(?m)^$([regex]::Escape($BusId))\s+.*Attached\s*$") {
        & usbipd detach --busid $BusId
        if ($LASTEXITCODE -ne 0) { throw 'Stale Bluetooth adapter attachment could not be reset' }
    }
    & usbipd attach --wsl CollegePhoneGateway --busid $BusId
    if ($LASTEXITCODE -ne 0) { throw 'Bluetooth adapter attachment failed' }
    Start-Sleep -Seconds 3
}
if (-not $adapterPresent) {
    $adapterAddress=(& wsl -d CollegePhoneGateway -u root -- sh -c "hciconfig -a | grep -i 'BD Address: 00:41:0E:E7:8A:18'") -join "`n"
    if (-not $adapterAddress) { throw 'Dedicated Bluetooth adapter did not appear inside WSL after attachment. No call placed.' }
}
& wsl -d CollegePhoneGateway -u root -- sh "$linuxRoot/scripts/start_phone_gateway.sh" $gateway.phone $linuxRoot
if ($LASTEXITCODE -ne 0) { throw 'Phone gateway startup failed' }
$connected=$false
for ($attempt=0; $attempt -lt 20; $attempt++) {
    $devices=(& wsl -d CollegePhoneGateway -u root -- asterisk -rx 'mobile show devices') -join "`n"
    if ($devices -match '(?m)^simphone\s+.*\sYes\s+Free\s') { $connected=$true; break }
    Start-Sleep -Seconds 2
}
if (-not $connected) { throw 'On the calling phone connect College Caller in Bluetooth settings, then retry. No call placed.' }
if (-not $ConnectOnly) {
    $receiverPhone=$student[0].parent_phone
    if ($receiverPhone -match '^\d{10}$') { $receiverPhone='+91'+$receiverPhone }
    & wsl -d CollegePhoneGateway -u root -- python3 "$linuxRoot/scripts/select_phone_gateway.py" --destination $receiverPhone --sim-number $SimNumber --student-id $StudentId
    if ($LASTEXITCODE -ne 0) { throw 'Phone route configuration failed' }
}
& (Join-Path $PSScriptRoot 'Start-ProjectServices.ps1')
Write-Host 'Phone Bluetooth connected and project services ready. No call placed.'
if (-not $ConnectOnly) { Write-Host 'Phone route configured. The SIM is selected on the handset, not by caller-ID spoofing.' }
Write-Host 'Receiver keypad delivery must be verified on a controlled call before running a batch.'
