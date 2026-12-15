[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath((Split-Path -Parent $PSScriptRoot))
$path = Join-Path $root 'runtime/deployment/sarvam-credentials.json'
$key = Read-Host 'Sarvam API subscription key (hidden)' -AsSecureString
if ($key.Length -eq 0) { throw 'Sarvam API key is required.' }
$body = @{ api_key_dpapi = (ConvertFrom-SecureString $key) } | ConvertTo-Json
[IO.File]::WriteAllText($path, $body, [Text.UTF8Encoding]::new($false))
Write-Host 'Sarvam key saved encrypted for this Windows user. No call placed.'
