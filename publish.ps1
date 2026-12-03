$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Run-Git { & git @args; if ($LASTEXITCODE -ne 0) { throw 'Git command failed' } }
function Run-Gh { & gh @args; if ($LASTEXITCODE -ne 0) { throw 'GitHub CLI command failed' } }
Run-Gh auth status
$owner = (gh api user --jq '.login').Trim()
if ($LASTEXITCODE -ne 0 -or !$owner) { throw 'Cannot determine GitHub account' }
Write-Host "Publishing public repository under $owner. Only project source files will be staged."
if ((Read-Host 'Type PUBLISH to proceed') -ne 'PUBLISH') { exit }
if (Test-Path .git) { throw 'Use a fresh extracted project folder' }
Run-Git init -b main
Run-Git config user.name 'Chaoran Chen'
$id = (gh api user --jq '.id').Trim()
if ($LASTEXITCODE -ne 0 -or !$id) { throw 'Cannot determine GitHub ID' }
Run-Git config user.email "$id+$owner@users.noreply.github.com"
Run-Git add -- convert.py fitbit.py wellness.py health_csv.py run.bat fitbit_only.bat wellness_only.bat README.md AUTHORS.md .gitignore publish.ps1 test_transfer.py
Run-Git commit -m 'Release v4.0.0'
Run-Gh repo create "$owner/apple-health-transfer" --public --source=. --remote=origin --push --description 'Local Apple Health to Garmin Connect transfer utility'
Run-Git tag v4.0.0
Run-Git push origin v4.0.0
Run-Gh release create v4.0.0 --repo "$owner/apple-health-transfer" --title 'v4.0.0' --notes 'Unified activity, Fitbit CSV, experimental wellness FIT and health archive exports.'
