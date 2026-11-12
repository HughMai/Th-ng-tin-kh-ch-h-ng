<#
.SYNOPSIS
    Pulls daily HTP SQLite database backups from the VPS to your local PC.
.DESCRIPTION
    Connects to 'hermes' via keyed SSH/SCP, copies all .db.gz files from /opt/backups/,
    stores them in $TargetDir (default: C:\Users\mth97\HTP_Backups), and prunes local files older than $RetainDays.
#>
param(
    [string]$TargetDir = "C:\Users\mth97\HTP_Backups",
    [int]$RetainDays = 30
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $TargetDir)) {
    New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null
    Write-Host "Created target directory: $TargetDir" -ForegroundColor Cyan
}

Write-Host "Syncing backups from VPS (hermes:/opt/backups/*.db.gz)..." -ForegroundColor Yellow
scp -q -o ConnectTimeout=10 hermes:/opt/backups/*.db.gz "$TargetDir"

$count = (Get-ChildItem -Path $TargetDir -Filter "*.db.gz").Count
Write-Host "Sync complete. Total snapshots in ${TargetDir}: $count" -ForegroundColor Green

# Prune older than $RetainDays
Get-ChildItem -Path $TargetDir -Filter "*.db.gz" | Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-$RetainDays) } | Remove-Item -Force
Write-Host "Pruned local snapshots older than $RetainDays days." -ForegroundColor Gray
