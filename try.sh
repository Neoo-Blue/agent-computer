sw_vers -productVersion; mkdir -p ~/.pc; echo no > ~/.pc/library-auto
perl -e 'alarm shift; exec @ARGV' 200 python -u noname.py . 2>&1 | cut -c1-400
case "$(sw_vers -productVersion)-$(uname -m)" in *-x86_64) export N=20;; *) export N=60;; esac
perl -e 'alarm shift; exec @ARGV' 1300 python -u macmix.py drag 2>&1 | cut -c1-1600
