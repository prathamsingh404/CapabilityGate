param([string]$Id,[string]$Goal,[string]$Risk,[string]$Next,[string]$Checks="uv run pytest -q")
$ErrorActionPreference='Stop'
$spec=Get-Content MASTER_SPEC.md
$rules=Get-Content AGENTS.md
if (!$rules -or $spec.Length -lt 2000) {throw 'Missing requirements'}
git add src tests
git diff --cached --stat
git diff --cached --check
if ($LASTEXITCODE) {throw "Inspect diff"}
$files=(git diff --cached --name-only) -join ', '
$result= & ([scriptblock]::Create($Checks)) | Tee-Object -Variable evidence | Out-Host
if ($LASTEXITCODE) {throw "Check failed"}
@"

## Checkpoint CG-$Id

### Objective and implementation
$Goal

### Requirements and research consulted
Phase $Id in MASTER_SPEC §35. See research inventories and docs/adr for source scope.

### Files changed
$files

### Tests executed
$Checks

### Observed results
$($evidence | Select-Object -Last 2 | Out-String)
### Security review and unresolved issues
$Risk

### Status
PASS for listed checks only. See REQUIREMENTS_MATRIX for phase coverage.

### Next action
$Next
"@ | Add-Content IMPLEMENTATION_LOG.md
"Phase $Id — $Goal. Checks passed within the scope of IMPLEMENTATION_LOG. Remaining concern — $Risk. Next — $Next." | Add-Content PROJECT_STATE.md
git add IMPLEMENTATION_LOG.md PROJECT_STATE.md
git commit -m $Goal
