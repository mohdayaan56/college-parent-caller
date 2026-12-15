[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'Start-ProjectServices.ps1')
& docker exec -e HF_HUB_OFFLINE=0 -e TRANSFORMERS_OFFLINE=0 college-parent-portable-caller-1 python -m scripts.install_name_transliteration
if ($LASTEXITCODE -ne 0) { throw 'IndicXlit name model installation failed.' }
