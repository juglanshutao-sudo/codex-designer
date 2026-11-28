param(
    [string]$TargetDir = (Join-Path $env:USERPROFILE ".gemini\config\skills\codex-designer")
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $TargetDir "scripts") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $TargetDir "references") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $TargetDir "examples") | Out-Null

Copy-Item -Force (Join-Path $RepoRoot "SKILL.md") (Join-Path $TargetDir "SKILL.md")
Copy-Item -Force (Join-Path $RepoRoot "references\*") (Join-Path $TargetDir "references")
Copy-Item -Force (Join-Path $RepoRoot "examples\*") (Join-Path $TargetDir "examples")

$ScriptFiles = @("codex_designer.py", "design_prompts.py", "codex-designer", "codex-designer.cmd")
foreach ($file in $ScriptFiles) {
    Copy-Item -Force (Join-Path $RepoRoot "scripts\$file") (Join-Path $TargetDir "scripts\$file")
}

$PyCache = Join-Path $TargetDir "scripts\__pycache__"
if (Test-Path $PyCache) { Remove-Item -Recurse -Force $PyCache }

Write-Output "installed_skill=$TargetDir"
python -B (Join-Path $TargetDir "scripts\codex_designer.py") doctor
