# Starts the lead scout bot hidden, logging to htp-agency/leads/bot.log. Run by the
# "HTP Lead Scout" scheduled task at logon (restarts it if it dies). Only ONE bot may poll Telegram.
$root = Split-Path (Split-Path $PSScriptRoot)
$running = Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object CommandLine -match 'lead_scout\.py"? bot'
if ($running) { exit 0 }
$p = Start-Process -FilePath "C:\Users\mth97\AppData\Local\Programs\Python\Python312\python.exe" `
    -ArgumentList "htp-agency/tools/lead_scout.py", "bot" -WorkingDirectory $root -WindowStyle Hidden `
    -RedirectStandardOutput "$root\htp-agency\leads\bot.log" -RedirectStandardError "$root\htp-agency\leads\bot.err.log" `
    -PassThru -Wait
exit $p.ExitCode  # non-zero -> the task's restart-on-failure kicks in
