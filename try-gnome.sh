# try-gnome.sh SYSTEM PART: GNOME of that Ubuntu in a container, pc installed in it as a person would, and the exams
exec 2>&1; t0=$(date +%s); said() { echo "##### $(( $(date +%s) - t0 )) s: $*"; }; mkdir -p /tmp/pics; chmod 777 /tmp/pics; case $2 in *old) cp before73.py pc_gnome.py;; esac; chmod -R a+rX .
for i in ubuntu:$1 public.ecr.aws/ubuntu/ubuntu:$1 ubuntu:$1 public.ecr.aws/ubuntu/ubuntu:$1; do sudo docker run -d --name gnome --network host --shm-size 512m -v $PWD:/src -v /tmp/pics:/tmp/pics $i sleep infinity > /dev/null && break; sleep 8; done
sudo sysctl -q kernel.yama.ptrace_scope=0; sudo docker exec gnome bash /src/gnome-in.sh $2 > /tmp/in.txt; tail -4 /tmp/in.txt; said "GNOME is installed"
sudo docker exec gnome bash /src/gnome-up.sh > /tmp/up.txt; tail -3 /tmp/up.txt; sudo docker exec -u mo gnome bash -c '. /src/gnome-env.sh; bash /src/reader-state.sh "before pc"'; said "GNOME runs"
sudo docker exec -u mo gnome bash -c '. /src/gnome-env.sh; sh /src/install.sh > /tmp/install.txt 2>&1; tail -6 /tmp/install.txt'; sudo docker exec -u mo gnome bash -c '. /src/gnome-env.sh; bash /src/reader-state.sh "after installing pc"'; said "pc is installed"
sudo docker exec gnome bash /src/gnome-up.sh > /tmp/up.txt; tail -3 /tmp/up.txt; sudo docker exec -u mo gnome bash -c '. /src/gnome-env.sh; bash /src/reader-state.sh "signed in once more"'; said "signed in once more"
sudo docker exec -u mo gnome bash /src/gnome-exam.sh $2; said "end"
