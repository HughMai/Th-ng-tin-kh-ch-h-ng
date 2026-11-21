$ErrorActionPreference = "SilentlyContinue"

$json = [Console]::In.ReadToEnd()
if ([string]::IsNullOrWhiteSpace($json)) {
    exit 0
}

try {
    $data = $json | ConvertFrom-Json -ErrorAction Stop
} catch {
    exit 0
}

$model = $null
if ($data.model) {
    if ($data.model.display_name) {
        $model = [string]$data.model.display_name
    } elseif ($data.model.id) {
        $model = [string]$data.model.id
    }
}

if ($env:ANTHROPIC_BASE_URL -match "z\.ai" -and $env:ANTHROPIC_DEFAULT_SONNET_MODEL) {
    $model = [string]$env:ANTHROPIC_DEFAULT_SONNET_MODEL
}

if ([string]::IsNullOrWhiteSpace($model)) {
    $model = "unknown"
}

$effort = "n/a"
if ($data.effort -and $data.effort.level) {
    $effort = [string]$data.effort.level
}

$pct = 0
if ($data.context_window -and $null -ne $data.context_window.used_percentage) {
    $pct = [int][Math]::Round([double]$data.context_window.used_percentage)
}
$pct = [Math]::Max(0, [Math]::Min(100, $pct))

$barWidth = 20
$filled = [int][Math]::Round(($pct / 100) * $barWidth)
$filled = [Math]::Max(0, [Math]::Min($barWidth, $filled))
$empty = $barWidth - $filled
$bar = ("#" * $filled) + ("-" * $empty)

$dir = ""
if ($data.workspace -and $data.workspace.current_dir) {
    $dir = Split-Path -Leaf ([string]$data.workspace.current_dir)
} elseif ($data.cwd) {
    $dir = Split-Path -Leaf ([string]$data.cwd)
}

$parts = @("model:$model", "effort:$effort", "ctx:$pct% [$bar]")
if (-not [string]::IsNullOrWhiteSpace($dir)) {
    $parts += "dir:$dir"
}

Write-Output ($parts -join " | ")
