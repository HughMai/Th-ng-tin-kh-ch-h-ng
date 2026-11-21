# Registers the Enki session digest as a Windows scheduled task.
# Runs every 5 minutes; the script itself decides whether the window has expired.

$ErrorActionPreference = "Stop"

$script = Join-Path $PSScriptRoot "digest.py"
$pythonw = (Get-Command pythonw).Source
$taskName = "Enki Session Digest"

$action = New-ScheduledTaskAction -Execute $pythonw -Argument "`"$script`" --roll" -WorkingDirectory $PSScriptRoot

# Fire at 11:00 local, then every 5 hours forever. The clock is authoritative:
# --roll does not consult the inferred window, because local transcripts cannot
# see quota spent from claude.ai, the desktop app, or subagent files.
# Note 24 is not divisible by 5, so the wall-clock time shifts +1h each day:
# 11:00, 16:00, 21:00, 02:00, 07:00, 12:00, 17:00 ...
$anchor = (Get-Date).Date.AddHours(11)
if ($anchor -lt (Get-Date)) { $anchor = $anchor.AddHours(5) }

$triggers = @(
    New-ScheduledTaskTrigger -Once -At $anchor `
        -RepetitionInterval (New-TimeSpan -Hours 5)
)

# WakeToRun pulls the machine out of sleep to hit the reset boundary (e.g. the
# 02:04 roll). It cannot wake from a full shutdown — leave the PC sleeping, not
# powered off. StartWhenAvailable covers boundaries missed anyway.
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 10) `
    -MultipleInstances IgnoreNew

# WakeToRun is ignored unless wake timers are permitted by the power plan.
# Enabled for AC only; battery is left alone.
powercfg /setacvalueindex SCHEME_CURRENT SUB_SLEEP RTCWAKE 1
powercfg /setactive SCHEME_CURRENT

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $triggers `
    -Settings $settings -Description "Rolls the Claude 5-hour window and sends an Enki work digest to Telegram." `
    -Force | Out-Null

Write-Host "Registered '$taskName' - first run $($anchor.ToString('HH:mm')), then every 5 hours."
Write-Host "Remove with: Unregister-ScheduledTask -TaskName '$taskName' -Confirm:`$false"
