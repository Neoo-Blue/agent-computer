# the free programs the jobs may use, from the public package list of Chocolatey
$ErrorActionPreference = 'Continue'
Set-MpPreference -DisableRealtimeMonitoring $true -ErrorAction SilentlyContinue
foreach ($p in 'libreoffice-fresh','gimp','inkscape','notepadplusplus','vlc','audacity','sumatrapdf','sqlitebrowser','gnucash','winmerge','paint.net','sgt-puzzles','anki','cherrytree','speedcrunch','focuswriter','irfanview') {
  $t = Get-Date; choco install $p -y --no-progress --limit-output *> "C:\exam\choco-$p.log"; "$p exit $LASTEXITCODE, $([int]((Get-Date) - $t).TotalSeconds) s" | Add-Content C:\exam\installed.txt }
'over' | Add-Content C:\exam\installed.txt
