[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$startupDirectory = Join-Path $root 'runtime/startup'
New-Item -ItemType Directory -Path $startupDirectory -Force | Out-Null

function Test-ProjectDocker {
    $process = New-Object System.Diagnostics.Process
    $process.StartInfo.FileName = (Get-Command docker).Source
    $process.StartInfo.Arguments = 'info --format {{.OSType}}'
    $process.StartInfo.UseShellExecute = $false
    $process.StartInfo.CreateNoWindow = $true
    $process.StartInfo.RedirectStandardOutput = $true
    $process.StartInfo.RedirectStandardError = $true
    try {
        $process.Start() | Out-Null
        if (-not $process.WaitForExit(4000)) { $process.Kill(); $process.WaitForExit(); return $false }
        return $process.ExitCode -eq 0 -and ($process.StandardOutput.ReadToEnd().Trim() -eq 'linux')
    } finally {
        $process.Dispose()
    }
}

if (-not (Test-ProjectDocker)) {
    # Recovery applies only while the Linux engine is unavailable. Never stop a healthy engine.
    if (Get-Process -Name 'Docker Desktop','com.docker.backend' -ErrorAction SilentlyContinue) {
        & docker desktop stop --force --timeout 10
        if (Test-ProjectDocker) { throw 'Docker became available during recovery; rerun without stopping its workloads.' }
        if (Get-Process -Name 'Docker Desktop','com.docker.backend' -ErrorAction SilentlyContinue) {
            throw 'Close the Docker startup-error dialog with Quit, then rerun this command.'
        }
    }
    $localRoot = [IO.Path]::GetFullPath($env:LOCALAPPDATA)
    foreach ($relative in @('Docker\run','docker-secrets-engine')) {
        $directory = [IO.Path]::GetFullPath((Join-Path $localRoot $relative))
        if (-not $directory.StartsWith($localRoot+'\',[StringComparison]::OrdinalIgnoreCase)) { throw 'Unexpected Docker IPC path' }
        if (Test-Path -LiteralPath $directory) {
            $staleSockets = @(Get-ChildItem -LiteralPath $directory -Force | Where-Object { $_.Attributes -band [IO.FileAttributes]::ReparsePoint })
            if ($staleSockets.Count) {
                $preserved = (Split-Path $directory -Leaf)+'.preserved-college-caller-'+[guid]::NewGuid().ToString('N')
                [IO.Directory]::Move($directory, (Join-Path (Split-Path $directory -Parent) $preserved))
                if ([IO.Directory]::Exists($directory)) { throw 'Docker socket directory remains after preservation; startup stopped.' }
                [IO.Directory]::CreateDirectory($directory) | Out-Null
                Write-Host "Preserved stale Docker IPC sockets in $preserved"
            }
        }
    }
    Start-Process -FilePath (Join-Path $env:ProgramFiles 'Docker\Docker\Docker Desktop.exe') -WindowStyle Hidden
    $ready = $false
    for ($attempt=0; $attempt -lt 30; $attempt++) {
        if (Test-ProjectDocker) { $ready=$true; break }
        Start-Sleep -Seconds 2
    }
    if (-not $ready) { throw 'Docker Linux engine did not become ready. Inspect Docker Desktop before retrying.' }
}

$compose = Join-Path $root 'runtime/deployment/compose.json'
$configuration = Get-Content -LiteralPath $compose -Raw | ConvertFrom-Json
$scripted = $configuration.services.caller.environment.SCRIPTED_IVR_ENABLED -eq 'true'
$sarvam = $configuration.services.caller.environment.TTS_ENGINE -eq 'sarvam'
$previousSarvamKey = $env:SARVAM_API_KEY
if ($sarvam) {
    $credentialPath = Join-Path $root 'runtime/deployment/sarvam-credentials.json'
    if (-not (Test-Path -LiteralPath $credentialPath)) { throw 'Save the Sarvam key with scripts/Save-SarvamCredentials.ps1 first.' }
    $saved = Get-Content -LiteralPath $credentialPath -Raw | ConvertFrom-Json
    $secret = ConvertTo-SecureString $saved.api_key_dpapi
    $pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secret)
    try { $env:SARVAM_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer) }
    finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer) }
    if (-not $env:SARVAM_API_KEY) { throw 'Stored Sarvam API key is empty.' }
}
$services = if ($scripted) {
    if ($sarvam) { @('pbx','caller') } else { @('pbx','vits','caller') }
} else {
    if ($sarvam) { @('pbx','stt','ollama','caller') } else { @('pbx','vits','stt','ollama','caller') }
}
try {
    & docker compose -p college-parent-portable -f $compose up -d --no-deps @services
    if ($LASTEXITCODE -ne 0) { throw 'Project service startup failed' }
    & docker compose -p college-parent-portable -f $compose restart caller
    if ($LASTEXITCODE -ne 0) { throw 'Caller restart failed; new webhook code is not active' }
    if ($scripted) {
        & docker stop college-parent-portable-stt-1 college-parent-portable-ollama-1 | Out-Null
    }
    if ($sarvam) { & docker stop college-parent-portable-vits-1 | Out-Null }
    for ($attempt=0; $attempt -lt 30; $attempt++) {
        try {
            $health=Invoke-RestMethod -Uri 'http://127.0.0.1:8113/health' -TimeoutSec 2
            if ($health.ok -and $health.csv) { Write-Host 'Project ready. No call placed.'; return }
        } catch { }
        Start-Sleep -Seconds 2
    }
    throw 'Caller is still starting. No call placed.'
} finally {
    if ($sarvam) {
        if ($null -eq $previousSarvamKey) { Remove-Item Env:SARVAM_API_KEY -ErrorAction SilentlyContinue }
        else { $env:SARVAM_API_KEY = $previousSarvamKey }
    }
}
