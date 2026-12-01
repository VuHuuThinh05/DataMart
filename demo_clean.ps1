param([string]$ProjectName = ('minimart_clean_' + (Get-Date -Format 'yyyyMMdd_HHmmss')))
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if ($ProjectName -notmatch '^minimart_clean_[a-z0-9_]+$') { throw 'Use a separate minimart_clean_* project.' }
function Run-Docker { & docker @args; if ($LASTEXITCODE -ne 0) { throw 'Docker failed; stop and inspect log. Keep the volume for diagnosis.' } }
$existing = docker volume ls --filter "label=com.docker.compose.project=$ProjectName" --format '{{.Name}}'
if ($LASTEXITCODE -ne 0) { throw 'Cannot inspect Docker volumes.' }
if ($existing) { throw 'Project already has a volume. Choose a new project name for a clean demonstration.' }
$env:PG_PORT='55434'
$env:DASHBOARD_PORT='8503'
$evidence="/project/evidence/$ProjectName"
Write-Host "Clean project: $ProjectName; PostgreSQL: 55434; dashboard: 8503"
Run-Docker compose -p $ProjectName up -d --wait --wait-timeout 120 postgres
Run-Docker compose -p $ProjectName build dashboard
Run-Docker compose -p $ProjectName run --rm -e "EVIDENCE_DIR=$evidence" tools python -u scripts/etl.py --causal-limit 2000000
Run-Docker compose -p $ProjectName run --rm -e "EVIDENCE_DIR=$evidence" tools python scripts/verify.py
Run-Docker compose -p $ProjectName run --rm -e "EVIDENCE_DIR=$evidence" tools python scripts/benchmark.py
Run-Docker compose -p $ProjectName run --rm -e "EVIDENCE_DIR=$evidence" tools python scripts/benchmark_design.py
# Replay demonstrates unchanged publication and no duplicate facts.
Run-Docker compose -p $ProjectName run --rm -e "EVIDENCE_DIR=$evidence" tools python -u scripts/etl.py --causal-limit 2000000
Run-Docker compose -p $ProjectName run --rm -e "EVIDENCE_DIR=$evidence" tools python scripts/verify.py
# Evidence is mounted at /app/evidence; select this clean project's reports.
$override = Join-Path $PSScriptRoot 'compose.clean.generated.yaml'
@"
services:
  dashboard:
    environment:
      EVIDENCE_DIR: /app/evidence/$ProjectName
"@ | Set-Content -Encoding UTF8 $override
Run-Docker compose -p $ProjectName -f compose.yaml -f $override up -d dashboard
Write-Host "Evidence: evidence/$ProjectName. Stop later: docker compose -p $ProjectName stop"
Start-Process 'http://localhost:8503'
