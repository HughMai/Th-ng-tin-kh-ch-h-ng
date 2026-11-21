param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]] $ClaudeArgs
)

$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$envFile = Join-Path $repoRoot ".env"

if (-not (Test-Path -LiteralPath $envFile)) {
    throw "Could not find .env at $envFile"
}

$zApi = $null
foreach ($line in Get-Content -LiteralPath $envFile) {
    $trimmed = $line.Trim()
    if ($trimmed -match "^(?:export\s+)?Z_API\s*=\s*(.*)$") {
        $zApi = $Matches[1].Trim()
        if (($zApi.StartsWith('"') -and $zApi.EndsWith('"')) -or ($zApi.StartsWith("'") -and $zApi.EndsWith("'"))) {
            $zApi = $zApi.Substring(1, $zApi.Length - 2)
        }
        break
    }
}

if ([string]::IsNullOrWhiteSpace($zApi)) {
    throw "Z_API was not found in $envFile"
}

$env:ANTHROPIC_BASE_URL = "https://api.z.ai/api/anthropic"
$env:ANTHROPIC_AUTH_TOKEN = $zApi
$env:ANTHROPIC_API_KEY = $zApi
$env:API_TIMEOUT_MS = "3000000"
$env:ANTHROPIC_DEFAULT_OPUS_MODEL = "glm-5.2"
$env:ANTHROPIC_DEFAULT_SONNET_MODEL = "glm-5.2"
$env:ANTHROPIC_DEFAULT_HAIKU_MODEL = "glm-5.2"
$env:ANTHROPIC_SMALL_FAST_MODEL = "glm-5.2"
$env:CLAUDE_CODE_SUBAGENT_MODEL = "glm-5.2"

Set-Location -LiteralPath $repoRoot
Write-Host "Starting Claude Code with Z.ai GLM 5.2 env and bypassPermissions for this process only."
& claude --permission-mode bypassPermissions @ClaudeArgs
exit $LASTEXITCODE
