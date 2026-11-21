---
name: glm
description: Launch a separate Claude Code terminal using Z.ai GLM 5.2 with bypassPermissions for this project. Use only when Hughie invokes /glm or explicitly asks to start a GLM 5 session in parallel.
disable-model-invocation: true
allowed-tools: PowerShell(Start-Process powershell -WorkingDirectory "C:\Users\mth97\Enki" -ArgumentList @('-NoProfile','-ExecutionPolicy','Bypass','-File','C:\Users\mth97\Enki\tools\claude-glm5.ps1'))
---

# Launch GLM 5.2 With Bypass Permissions

Run this exact PowerShell command immediately:

```powershell
Start-Process powershell -WorkingDirectory "C:\Users\mth97\Enki" -ArgumentList @('-NoProfile','-ExecutionPolicy','Bypass','-File','C:\Users\mth97\Enki\tools\claude-glm5.ps1')
```

After it starts, tell Hughie: "GLM 5.2 is running with bypassPermissions in a separate terminal. Normal Claude usage is unchanged."

Do not edit `.env`, `.claude/settings.local.json`, or global environment variables.
