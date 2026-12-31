# Sets up pc: lets an AI agent on this computer use its programs. Everything goes into %USERPROFILE%\.pc
# Remove it again: pc agents off (takes the guide away from your agents), pc sleep, then delete that folder
& {  # in a scope of its own, so that nothing of this stays behind in your window
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
$from = '__FROM__'; $sums = '__SUMS__'; $parts = 'pc.py', 'pc_go.py', 'pc_eyes.py', 'pc_hands.py', 'pc_draw.py', 'pc_web.py', 'pc_lanes.py', 'pc_show.py', 'pc_look.py', 'pc_tips.py', 'pc_system.py', 'pc_live.py', 'pc_learn.py', 'pc_play.py', 'pc_sight.py', 'pc_inside.py', 'pc_own.py', 'pc_again.py', 'pc_past.py', 'pc_save.py', 'pc_board.py', 'pc_reflex.py', 'pc_task.py', 'pc_orders.py', 'pc_think.py', 'pc_react.py', 'pc_ways.py', 'pc_world.py', 'pc_asks.py', 'pc_wish.py', 'pc_shell.py', 'pc_view.py', 'pc_extra.py', 'pc_mind.py', 'pc_blocks.py', 'pc_eyes_else.py', 'pc_hands_else.py', 'pc_linux.py', 'pc_gnome.py', 'pc_kde.py', 'pc_mac.py', 'pc_blender.py', 'pc_gimp.py', 'pc_agents.py', 'pc_mcp.py', 'pc_phone.py', 'pyproject.toml'
$pages = 'SKILL.md', 'steps.md'; $want = @{}; foreach ($f in $pages) { $want[$f] = '__' }; foreach ($f in $parts) { $want[$f] = '__' }
if ($sums -notlike '__*') { foreach ($p in $sums -split ';') { $k, $v = $p -split '='; $want[$k] = $v } }
if ($from -like '__*') { $from = $PSScriptRoot }  # run from a copy of the repository
$me = $env:USERPROFILE; $root = Join-Path $me '.pc'; $bin = Join-Path $root 'bin'; $app = Join-Path $root 'app'; $py = Join-Path $root 'py\Scripts\python.exe'
$tar = "$env:SystemRoot\System32\tar.exe"; $log = Join-Path $root 'install.log'
New-Item -ItemType Directory -Force $bin, $app | Out-Null
$arm = $env:PROCESSOR_ARCHITECTURE -eq 'ARM64'
$cpu = if ($arm) { 'aarch64' } else { 'x86_64' }
$uvSha = if ($arm) { '8499027486706f43a068b484e8ff22cc2eafe84d9207da46de848832544ff404' } else { '4599e5fcab7f4eb1c1524c2ead0a95f825971b5d32015cdc22477193b4b7e27f' }
$adSha = if ($arm) { '7e8962f55c58cd52e21363bd3b45cf41073bdc53f80df59ce340a3d8c6e6c1b2' } else { '6eedf935ad62b73bd8fe2ce029d870694455f9a0b26bc5a548d4e0eebf8a0f7d' }
function Fetch($url, $sha, $out) {
  if (Test-Path $url) { Copy-Item $url $out -Force } else { Invoke-WebRequest -UseBasicParsing $url -OutFile $out }
  if ($sha -notlike '__*' -and (Get-FileHash $out -Algorithm SHA256).Hash -ne $sha) { Remove-Item $out; throw "The download of $url is not the expected file. Nothing was installed from it." }
}
function Run($exe) { $ErrorActionPreference = 'Continue'; & $exe @args 2>&1 | ForEach-Object { "$_" } | Out-File -Append $log; if ($LASTEXITCODE) { Get-Content $log -Tail 15; throw "$exe $args failed" } }
function Swap($new, $to) {  # a program that is running can be renamed but not replaced, and one that is the same is left alone
  if (Test-Path $to) { if ((Get-FileHash $to).Hash -eq (Get-FileHash $new).Hash) { return }; Move-Item $to "$to-$(Get-Random).old" -Force }
  Copy-Item $new $to
}
function Unpack($name, $url, $sha) {
  Fetch $url $sha "$root\$name"; if (Test-Path "$root\new") { Remove-Item "$root\new" -Recurse -Force }; New-Item -ItemType Directory "$root\new" | Out-Null
  Run $tar -xf $name -C new; Get-ChildItem "$root\new" -Recurse -File | ForEach-Object { Swap $_.FullName "$bin\$($_.Name)" }; Remove-Item "$root\new", "$root\$name" -Recurse -Force
}
# Python, its packages and the downloads stay inside .pc, and packages are taken as they were on this day
$ours = @{ UV_PYTHON_INSTALL_DIR = "$root\python"; UV_TOOL_DIR = "$root\tools"; UV_TOOL_BIN_DIR = $bin; UV_CACHE_DIR = "$root\cache"; UV_PYTHON_PREFERENCE = 'only-managed'; UV_NO_CONFIG = '1'; UV_EXCLUDE_NEWER = '2026-12-23T00:00:00Z' }
$old = @{}; foreach ($k in $ours.Keys) { $old[$k] = [Environment]::GetEnvironmentVariable($k); [Environment]::SetEnvironmentVariable($k, $ours[$k]) }
Push-Location $root  # tar cannot read a path with letters from another language, so it gets none
try {
  $have = "uv 0.14.0, agent-desktop 1.4.1, packages of $($ours.UV_EXCLUDE_NEWER)"; $was = ''
  if (Test-Path "$root\tools.txt") { $was = [IO.File]::ReadAllText("$root\tools.txt") }
  elseif (-not ("$bin\uv.exe", "$bin\agent-desktop.exe", "$bin\browser-use.exe" | Where-Object { -not (Test-Path $_) })) { $was = 'uv 0.14.0, agent-desktop 1.4.1, packages of 2026-12-23T00:00:00Z' }  # version 0.1.0 did not write it down
  $same = (Test-Path $py) -and $was -eq $have
  Get-ChildItem "$bin\*.old" | Remove-Item -ErrorAction SilentlyContinue
  if (-not $same) {  # an update mostly changes pc alone
    Write-Host '1/4 tools'
    Get-Process agent-desktop -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$bin*" } | Stop-Process -Force
    Unpack uv.zip "https://github.com/astral-sh/uv/releases/download/0.14.0/uv-$cpu-pc-windows-msvc.zip" $uvSha
    Unpack ad.tgz "https://github.com/vercel-labs/agent-desktop/releases/download/v1.4.1/agent-desktop-v1.4.1-$cpu-pc-windows-msvc.tar.gz" $adSha
  }
  Write-Host '2/4 the pc command and its guide'
  Remove-Item $app -Recurse -Force; New-Item -ItemType Directory $app | Out-Null  # what the last build left there would be used again
  foreach ($f in $parts) { Fetch "$from/$f" $want[$f] "$app\$f" }
  if (-not (Test-Path $py)) { Run "$bin\uv.exe" venv --python 3.12 "$root\py" }
  Run "$bin\uv.exe" pip install --python $py --reinstall-package agent-computer $app
  Swap "$root\py\Scripts\pc.exe" "$bin\pc.exe"
  foreach ($f in 'pc.cmd', 'pc', 'pc.py') { if (Test-Path "$bin\$f") { Remove-Item "$bin\$f" } }  # from earlier versions
  foreach ($f in $pages) { $page = if (Test-Path "$from/skill/$f") { "$from/skill/$f" } else { "$from/$f" }; Fetch $page $want[$f] "$app\$f" }
  $said = & { $ErrorActionPreference = 'Continue'; & "$bin\pc.exe" agents 2>&1 | ForEach-Object { "$_" } }  # puts it where each agent on this computer looks for guides. A folder that cannot be written is told on stderr, and that alone must not end the installation
  if ($LASTEXITCODE) { throw "The guide could not be put in its place: $said" }
  if (-not $same) {
    Write-Host '3/4 browser control'
    Run "$bin\uv.exe" tool install --force --python 3.12 browser-use
    [IO.File]::WriteAllText("$root\tools.txt", $have)
  }
  Remove-Item "$root\cache" -Recurse -Force -ErrorAction SilentlyContinue
  # your PATH is read and written as it is, with names like %JAVA_HOME% left in place
  $key = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Environment', $true); $p = [string]$key.GetValue('Path', '', 'DoNotExpandEnvironmentNames')
  if (($p -split ';') -notcontains $bin) {
    $key.SetValue('Path', ((@($p.TrimEnd(';'), $bin) | Where-Object { $_ }) -join ';'), 'ExpandString')
    [Environment]::SetEnvironmentVariable('PC_HELLO', '1', 'User'); [Environment]::SetEnvironmentVariable('PC_HELLO', [NullString]::Value, 'User')  # tells Windows that the variables changed
  }
  $key.Close(); if (($env:Path -split ';') -notcontains $bin) { $env:Path = "$env:Path;$bin" }
  if (-not $env:PC_UPDATE) {
    Write-Host '4/4 check'
    & "$bin\pc.exe" check
    Write-Host ''; Write-Host 'Ready. Say to your agent, for example:'
    Write-Host '  Use this computer: open Notepad, write a shopping list and save it to my Documents.'
    Write-Host 'One that was open before and does not know what you mean: close it and start it again.'
    Write-Host ''; $said | ForEach-Object { Write-Host "$_" }  # its last line tells an agent that has just installed this how to begin at once
  }
} finally { Pop-Location; foreach ($k in $old.Keys) { if ($null -eq $old[$k]) { Remove-Item "Env:$k" } else { [Environment]::SetEnvironmentVariable($k, $old[$k]) } } }
}
