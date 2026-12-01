$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Run-Docker { & docker @args; if ($LASTEXITCODE -ne 0) { throw 'Test failed; inspect evidence/tests and the error above.' } }
Run-Docker compose -p minimart_demo build dashboard
Run-Docker compose -p minimart_demo --profile test run --rm test
Run-Docker compose -p minimart_demo --profile test run --rm test python tests/test_upgrade.py
Run-Docker compose -p minimart_demo --profile test run --rm test python tests/test_rfm_v1.py
Run-Docker compose -p minimart_demo --profile test run --rm test python tests/test_demo_limit.py
Run-Docker compose -p minimart_demo --profile test run --rm test python tests/test_ui.py
Run-Docker compose -p minimart_demo --profile test run --rm test python tests/test_chart_axes.py
