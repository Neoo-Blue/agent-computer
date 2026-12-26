# both ways as on the first day: the released 0.3.0 put in place anew by its own installer, nothing left of the new way, no memory in either
$ErrorActionPreference = 'Continue'; Set-Location C:\
if (Test-Path "$HOME\.pc\bin\pc.exe") { & "$HOME\.pc\bin\pc.exe" sleep }
if (Test-Path "$HOME\.pc-new\code\pc_go.py") { $env:PC_HOME = "$HOME\.pc-new"; & "$HOME\.pc\py\Scripts\python.exe" "$HOME\.pc-new\code\pc_go.py" sleep; Remove-Item Env:PC_HOME }
Start-Sleep 2; Get-Process | Where-Object { $_.Path -like "$HOME\.pc*" } | ForEach-Object { "still there: $($_.Path)"; Stop-Process -Id $_.Id -Force }; Start-Sleep 1
Remove-Item -Recurse -Force "$HOME\.pc", "$HOME\.pc-new", "$HOME\.claude\skills\use-this-computer" -ErrorAction SilentlyContinue
"left of them: $((Test-Path "$HOME\.pc"), (Test-Path "$HOME\.pc-new"), (Test-Path "$HOME\.claude\skills\use-this-computer"))"
Invoke-RestMethod https://github.com/Neoo-Blue/agent-computer/releases/download/v0.3.0/install.ps1 | Invoke-Expression
Remove-Item -Recurse -Force C:\exam\base.json, C:\exam\out, C:\exam\tryout, C:\exam\stop, C:\exam\work -ErrorAction SilentlyContinue
"guide: $((Get-Item "$HOME\.claude\skills\use-this-computer\SKILL.md").Length) bytes, memory: $((Get-ChildItem "$HOME\.pc\know", "$HOME\.pc\maps" -Recurse -File -ErrorAction SilentlyContinue | Measure-Object).Count) files"
"core: $(git -C C:\exam\core rev-parse HEAD) $((git -C C:\exam\core status --short | Measure-Object).Count) changed"
'over'
