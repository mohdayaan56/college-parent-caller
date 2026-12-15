[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'Save-SarvamCredentials.ps1')
& (Join-Path $PSScriptRoot 'Enable-SarvamTts.ps1')
Write-Host 'New Sarvam key is active. No call placed.'
