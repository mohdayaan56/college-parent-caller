[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath((Split-Path -Parent $PSScriptRoot))
$state = Join-Path $root 'runtime/deployment'
if (-not (Test-Path -LiteralPath (Join-Path $state 'sarvam-credentials.json'))) {
    throw 'Save the key first with scripts/Save-SarvamCredentials.ps1.'
}
$composePath = Join-Path $state 'compose.json'
$overridePath = Join-Path $state 'caller-overrides.json'
$originalCompose = [IO.File]::ReadAllText($composePath)
$originalOverride = if (Test-Path -LiteralPath $overridePath) { [IO.File]::ReadAllText($overridePath) } else { $null }
$compose = $originalCompose | ConvertFrom-Json
$compose.services.caller.environment | Add-Member -NotePropertyName TTS_ENGINE -NotePropertyValue 'sarvam' -Force
$compose.services.caller.environment | Add-Member -NotePropertyName SARVAM_API_KEY -NotePropertyValue '${SARVAM_API_KEY}' -Force
$override = if ($originalOverride) { $originalOverride | ConvertFrom-Json } else { [pscustomobject]@{} }
$override | Add-Member -NotePropertyName TTS_ENGINE -NotePropertyValue 'sarvam' -Force
$override | Add-Member -NotePropertyName SARVAM_API_KEY -NotePropertyValue '${SARVAM_API_KEY}' -Force
try {
    [IO.File]::WriteAllText($composePath, ($compose | ConvertTo-Json -Depth 30), [Text.UTF8Encoding]::new($false))
    [IO.File]::WriteAllText($overridePath, ($override | ConvertTo-Json -Depth 10), [Text.UTF8Encoding]::new($false))
    & (Join-Path $PSScriptRoot 'Start-ProjectServices.ps1')
    & docker exec college-parent-portable-caller-1 python -c "from app.config import settings; assert settings.tts_engine == 'sarvam' and settings.sarvam_api_key; print('Caller uses Sarvam TTS')"
    if ($LASTEXITCODE -ne 0) { throw 'Caller did not receive Sarvam configuration.' }
} catch {
    [IO.File]::WriteAllText($composePath, $originalCompose, [Text.UTF8Encoding]::new($false))
    if ($null -ne $originalOverride) {
        [IO.File]::WriteAllText($overridePath, $originalOverride, [Text.UTF8Encoding]::new($false))
    } else {
        Remove-Item -LiteralPath $overridePath -ErrorAction SilentlyContinue
    }
    throw
}
