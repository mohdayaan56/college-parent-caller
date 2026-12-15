[CmdletBinding()]
param(
    [string]$CsvPath,
    [string]$DateFormat,
    [switch]$Execute,
    [ValidateRange(1,15)][int]$Limit = 15,
    [ValidateRange(60,3600)][int]$WaitSeconds = 600
)
$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath((Split-Path -Parent $PSScriptRoot))
$activeCsv = [IO.Path]::GetFullPath((Join-Path $root 'runtime/deployment/students.csv'))
if (-not $CsvPath) {
    $CsvPath = if (Test-Path -LiteralPath $activeCsv) { $activeCsv } else { Join-Path $root 'data/faculty_students_template.csv' }
}
$source = [IO.Path]::GetFullPath((Resolve-Path -LiteralPath $CsvPath).Path)
$data = [IO.Path]::GetFullPath((Join-Path $root 'data'))
if ($source.Equals($activeCsv, [StringComparison]::OrdinalIgnoreCase)) {
    $containerPath = '/workspace/runtime/deployment/students.csv'
    if (-not $DateFormat) { $DateFormat = 'iso' }
} elseif ($source.StartsWith($data + '\', [StringComparison]::OrdinalIgnoreCase)) {
    $containerPath = '/workspace/data/' + $source.Substring($data.Length + 1).Replace('\','/')
    if (-not $DateFormat) { $DateFormat = 'day_first' }
} else {
    throw 'Use the uploaded active CSV or a CSV inside the project data folder.'
}
if (@('iso','day_first','month_first') -notcontains $DateFormat) { throw 'DateFormat must be iso, day_first or month_first.' }
& (Join-Path $PSScriptRoot 'Start-ProjectServices.ps1')
if ($Execute) {
    $route = (& docker exec college-parent-portable-caller-1 python -c "from app.config import settings; print(settings.outbound_channel_driver)") -join "`n"
    if ($LASTEXITCODE -ne 0 -or $route.Trim() -ne 'mobile') { throw 'Caller is not configured for the Bluetooth phone route.' }
    $device = (& wsl -d CollegePhoneGateway -u root -- asterisk -rx 'mobile show devices') -join "`n"
    if ($LASTEXITCODE -ne 0 -or $device -notmatch '(?m)^simphone\s+.*\sYes\s+Free\s') {
        throw 'The paired SIM phone is not connected and free. Run Setup-PhoneCalling.ps1 first.'
    }
    $target = Get-Content (Join-Path $root 'runtime/deployment/bluetooth/call-target.json') -Raw | ConvertFrom-Json
    $sim = ($target.expected_sim_number -replace '\D','')
    foreach ($row in (Import-Csv -LiteralPath $source)) {
        $number = ($row.parent_phone -replace '\D','')
        if ($number -eq $sim -or ('91' + $number) -eq $sim) {
            throw "Student $($row.student_id) points to the calling SIM; no calls placed."
        }
    }
}
$arguments = @('exec','college-parent-portable-caller-1','python','-m','scripts.run_bluetooth_campaign',
    '--csv',$containerPath,'--date-format',$DateFormat,'--limit',"$Limit",'--wait-seconds',"$WaitSeconds")
if ($Execute) { $arguments += '--execute' }
& docker @arguments
if ($LASTEXITCODE -ne 0) { throw 'Faculty CSV validation or campaign failed. Review the message above; no further calls are being placed.' }
