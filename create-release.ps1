param(
    [string]$RepoName = "qzxy-slim",
    [ValidateSet("public", "private")][string]$Visibility = "public",
    [string]$Tag = "v1.0.0",
    [string]$AssetsDir = (Join-Path $PSScriptRoot "..\..\..\deliverables")
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$AssetsDir = (Resolve-Path $AssetsDir).Path

function Require-Command([string]$Name, [string]$Hint) {
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "Missing command '$Name'. $Hint"
    }
}

Require-Command "git" "Install Git for Windows and reopen the terminal."
Require-Command "gh" "Install GitHub CLI (https://cli.github.com/) and run 'gh auth login'."

& gh auth status | Out-Host
if ($LASTEXITCODE -ne 0) {
    throw "GitHub CLI is not authenticated. Run 'gh auth login' first."
}

Set-Location $RepoRoot

if (-not (Test-Path (Join-Path $RepoRoot ".git"))) {
    & git init -b main | Out-Host
    & git config user.name | Out-Null
    if ($LASTEXITCODE -ne 0) { & git config user.name "QzxySlim" }
    & git config user.email | Out-Null
    if ($LASTEXITCODE -ne 0) { & git config user.email "qzxy-slim@users.noreply.github.com" }
}

& git add README.md NOTICE.md RELEASE_NOTES.md .gitignore SHA256SUMS.txt docs tools scripts
& git commit -m "docs: add QzxySlim 6.5.28 reverse engineering report" | Out-Host

$HasRemote = (& git remote 2>$null) -contains "origin"
if (-not $HasRemote) {
    & gh repo create $RepoName "--$Visibility" --source "." --remote origin --push | Out-Host
} else {
    & git push -u origin HEAD | Out-Host
}

$Assets = @(
    (Join-Path $AssetsDir "趣智校园_6.5.28_精简无广告.apk"),
    (Join-Path $AssetsDir "趣智校园_6.5.28_修复原版.apk"),
    (Join-Path $AssetsDir "趣智去广告_LSPosed_1.4_适配6.5.31.apk")
)
foreach ($Asset in $Assets) {
    if (-not (Test-Path $Asset)) { throw "Missing release asset: $Asset" }
}

$Notes = Join-Path $RepoRoot "RELEASE_NOTES.md"
& gh release create $Tag @Assets --title "QzxySlim v1.0.0 - 趣智校园 6.5.28 去广告精简版" --notes-file $Notes | Out-Host
$ReleaseUrl = (& gh release view $Tag --json url --jq .url 2>$null)
Write-Host "Published release: $ReleaseUrl"
