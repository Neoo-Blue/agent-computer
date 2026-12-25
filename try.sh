sw_vers -productVersion; mkdir -p ~/.pc; echo no > ~/.pc/library-auto
case "$(sw_vers -productVersion)-$(uname -m)" in *-x86_64) what=settings;; 26*) what=drag; export N=60;; *) what=keys;; esac
perl -e 'alarm shift; exec @ARGV' 900 python -u macmix.py $what 2>&1 | cut -c1-1600
