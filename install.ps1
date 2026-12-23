# Sets up pc: lets an AI agent on this computer use its programs. Everything goes into %USERPROFILE%\.pc
# Remove it again: delete that folder, %USERPROFILE%\.claude\skills\pc and %USERPROFILE%\.agents\skills\pc
& {  # in a scope of its own, so that nothing of this stays behind in your window
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
$from = '__FROM__'; $want = @{ 'pc.py' = '__PC_SHA__'; 'pyproject.toml' = '__TOML_SHA__'; 'SKILL.md' = '__SKILL_SHA__' }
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
# Python, its packages and the downloads stay inside .pc, and packages are taken as they were on this day
$ours = @{ UV_PYTHON_INSTALL_DIR = "$root\python"; UV_TOOL_DIR = "$root\tools"; UV_TOOL_BIN_DIR = $bin; UV_CACHE_DIR = "$root\cache"; UV_PYTHON_PREFERENCE = 'only-managed'; UV_NO_CONFIG = '1'; UV_EXCLUDE_NEWER = '2026-12-23T00:00:00Z' }
$old = @{}; foreach ($k in $ours.Keys) { $old[$k] = [Environment]::GetEnvironmentVariable($k); [Environment]::SetEnvironmentVariable($k, $ours[$k]) }
Push-Location $root  # tar cannot read a path with letters from another language, so it gets none
try {
  $have = "uv 0.14.0, agent-desktop 1.4.1, packages of $($ours.UV_EXCLUDE_NEWER)"; $same = (Test-Path $py) -and (Test-Path "$root\tools.txt") -and ([IO.File]::ReadAllText("$root\tools.txt") -eq $have)
  if (-not $same) {  # an update mostly changes pc alone
    Write-Host '1/4 tools'
    Get-Process agent-desktop -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$bin*" } | Stop-Process -Force
    Fetch "https://github.com/astral-sh/uv/releases/download/0.14.0/uv-$cpu-pc-windows-msvc.zip" $uvSha "$root\uv.zip"
    Run $tar -xf uv.zip -C bin; Remove-Item "$root\uv.zip"
    Fetch "https://github.com/vercel-labs/agent-desktop/releases/download/v1.4.1/agent-desktop-v1.4.1-$cpu-pc-windows-msvc.tar.gz" $adSha "$root\ad.tgz"
    Run $tar -xzf ad.tgz -C bin; Remove-Item "$root\ad.tgz"
  }
  Write-Host '2/4 the pc command and its guide'
  foreach ($f in 'pc.py', 'pyproject.toml') { Fetch "$from/$f" $want[$f] "$app\$f" }
  if (-not (Test-Path $py)) { Run "$bin\uv.exe" venv --python 3.12 "$root\py" }
  Run "$bin\uv.exe" pip install --python $py --reinstall-package agent-computer $app
  Get-ChildItem "$bin\*.old" | Remove-Item -ErrorAction SilentlyContinue
  if (Test-Path "$bin\pc.exe") { Move-Item "$bin\pc.exe" "$bin\pc-$(Get-Random).old" }  # may be running; it can be renamed but not replaced
  Copy-Item "$root\py\Scripts\pc.exe" "$bin\pc.exe"
  foreach ($f in 'pc.cmd', 'pc', 'pc.py') { if (Test-Path "$bin\$f") { Remove-Item "$bin\$f" } }  # from earlier versions
  $guide = if (Test-Path "$from/skill/SKILL.md") { "$from/skill/SKILL.md" } else { "$from/SKILL.md" }
  foreach ($d in "$me\.claude\skills\pc", "$me\.agents\skills\pc") { New-Item -ItemType Directory -Force $d | Out-Null; Fetch $guide $want['SKILL.md'] "$d\SKILL.md" }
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
    Write-Host ''
    Write-Host 'Ready. Open a NEW terminal, start claude, and say for example:'
    Write-Host '  Use this computer: open Notepad, write a shopping list and save it to my Documents.'
  }
} finally { Pop-Location; foreach ($k in $old.Keys) { if ($null -eq $old[$k]) { Remove-Item "Env:$k" } else { [Environment]::SetEnvironmentVariable($k, $old[$k]) } } }
}
