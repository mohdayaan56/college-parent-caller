param([Parameter(Mandatory=$true)][string]$CsvPath, [ValidateSet('iso','day_first','month_first')][string]$DateFormat='day_first')
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Net.Http
$root = Split-Path -Parent $PSScriptRoot
$secrets = Get-Content (Join-Path $root 'runtime/deployment/credentials.json') -Raw | ConvertFrom-Json
$path = (Resolve-Path -LiteralPath $CsvPath).Path
$client = New-Object System.Net.Http.HttpClient
$client.Timeout = [TimeSpan]::FromMinutes(30)
$form = New-Object System.Net.Http.MultipartFormDataContent
$stream = [IO.File]::OpenRead($path)
try {
    $client.DefaultRequestHeaders.Add('X-Admin-Token', $secrets.admin_token)
    $content = New-Object System.Net.Http.StreamContent($stream)
    $form.Add($content, 'file', [IO.Path]::GetFileName($path))
    $dateContent = New-Object System.Net.Http.StringContent($DateFormat)
    $form.Add($dateContent, 'date_format')
    $response = $client.PostAsync('http://127.0.0.1:8113/faculty/upload', $form).GetAwaiter().GetResult()
    $body = $response.Content.ReadAsStringAsync().GetAwaiter().GetResult()
    if (-not $response.IsSuccessStatusCode) { throw $body }
    $body
} finally {
    $form.Dispose()
    $stream.Dispose()
    $client.Dispose()
}
