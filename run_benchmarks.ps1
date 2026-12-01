$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
if (!(Test-Path '.\compose.yaml')) { throw 'Open the project folder containing compose.yaml.' }
function Run-Docker { & docker @args; if ($LASTEXITCODE -ne 0) { throw 'Measurement failed. Send the error above; do not delete data or volumes.' } }
Write-Host '[1/4] Check current published data (no CSV reload)...'
Run-Docker compose -p minimart_demo run --rm tools python scripts/verify.py
Write-Host '[2/4] BM01: calculate totals versus read saved totals...'
Run-Docker compose -p minimart_demo run --rm tools python -u scripts/benchmark.py
Write-Host '[3/4] BM02/BM03: partition and index experiments...'
Run-Docker compose -p minimart_demo run --rm tools python -u scripts/benchmark_design.py
Write-Host '[4/4] Check reports and publication version...'
Run-Docker compose -p minimart_demo run --rm tools python scripts/check_benchmarks.py
# Recreate only the dashboard so its evidence bind mount points to THIS folder.
Run-Docker compose -p minimart_demo up -d --no-deps --force-recreate dashboard
Write-Host 'DONE. Open http://localhost:8502 and select the query-speed page, then reload.'
