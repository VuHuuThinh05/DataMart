$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
if (!(Test-Path '.\compose.yaml')) { throw 'Copy this update into the existing project folder containing compose.yaml first.' }
function Run-Docker { & docker @args; if ($LASTEXITCODE -ne 0) { throw 'Update failed. Send the error above. Do not delete the database.' } }
Write-Host 'Building the updated dashboard. Existing published data is reused.'
Run-Docker compose -p minimart_demo build dashboard
Run-Docker compose -p minimart_demo up -d --no-deps --force-recreate dashboard
& (Join-Path $PSScriptRoot 'run_benchmarks.ps1')
Start-Process 'http://localhost:8502'
