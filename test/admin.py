"""What only an administrator can do, on Linux: a disk, packages, people, the time, a process, a file of the system and a printer, each in the program a person would take for it.
With a stop watch, learned from nothing, and with a proof from the system itself. For a computer that nobody uses, where sudo asks for no password (pc admin on does that too) and pc yolo is on; everything is taken back at the end.
admin.py [WORD ..]   only the jobs with this word in their name.   -k   what is known of the programs stays known"""
import subprocess, sys
import jobs; from jobs import T, exam, pc
jobs.HOME = jobs.pathlib.Path.home() / '.pc'  # what the person has allowed stands in theirs
def sh(line): return subprocess.run(line, shell=True, capture_output=True, text=True).stdout.strip()
LOOP = []
def disk(): sh(f'truncate -s 300M {T}/disk.img'); LOOP[:] = [sh(f'sudo -n losetup -f --show {T}/disk.img')]; return f'''
open GParted admin {LOOP[0]}
click gparted "Device > Create Partition Table..."
click gparted Apply
wait gparted idle
click gparted New
type gparted ARCHIVE "Label:"
click gparted Add
key gparted ctrl+return
click gparted Apply
wait gparted "All operations successfully completed" 30
click gparted Close
'''
def package(): sh('sudo -n apt-get purge -y cowsay; sudo -n apt-get install -y libtext-charwidth-perl'); return '''
open Synaptic admin
click synaptic Search
type synaptic cowsay
key synaptic return
right synaptic cowsay#2
click synaptic "Mark for Installation"
click synaptic Apply
wait synaptic "last opportunity"
click synaptic Apply
wait synaptic "Changes applied" 60
click synaptic Close
'''
def process(): subprocess.Popen(['sudo', '-n', 'sleep', '98765']); return '''
open xfce4-taskmanager admin
right xfce4-taskmanager "sleep 98765"
click xfce4-taskmanager Terminate
click xfce4-taskmanager Yes
'''
def system_file(): sh('printf "first line\\n" | sudo -n tee /etc/pc-exam.conf; sudo -n chmod 600 /etc/pc-exam.conf'); return '''
open Mousepad admin /etc/pc-exam.conf
key mousepad ctrl+end
type mousepad "second line"
key mousepad ctrl+s
wait mousepad still
'''
def printer(): sh('sudo -n systemctl start cups; sudo -n lpadmin -x HP-LaserJet'); return '''
open system-config-printer admin
click system-config-printer Add#1
type "New Printer" ipp://10.0.0.9/ipp/print "Enter device URI"
click "New Printer" Forward
wait "New Printer" "Choose Driver" 20
click "New Printer" HP
click "New Printer" Forward
click "New Printer" LaserJet
click "New Printer" Forward
wait "New Printer" Duplexer
click "New Printer" Forward
wait "New Printer" Apply
click "New Printer" Apply
click system-config-printer Cancel
'''
JOBS = {
 'a disk (GParted)': ('GParted admin', 'gparted', [], disk, lambda: 'LABEL="ARCHIVE"' in (s := sh(f'sudo -n blkid {LOOP[0]}p1')) and 'TYPE="ext4"' in s),
 'a package (Synaptic)': ('Synaptic admin', 'synaptic', [], package, lambda: sh("dpkg-query -W -f '${Status}' cowsay") == 'install ok installed'),
 'a new person (users-admin)': ('users-admin', 'users-admin', [], '''
open users-admin
click users-admin Add
type users-admin "Test Person" Name:
type users-admin tperson Username:
click users-admin OK
click users-admin "Generate random password"
click users-admin OK
''', lambda: 'Test Person' in sh('getent passwd tperson')),
 'the time zone (time-admin)': ('time-admin', 'time-admin', [], '''
open time-admin
click time-admin "Time zone:"
type time-admin America/New_York "Time zone:"
click time-admin Close
''', lambda: sh('cat /etc/timezone') == 'America/New_York'),
 'a process of the system (Task Manager)': ('xfce4-taskmanager admin', 'xfce4-taskmanager', [], process, lambda: not sh('pgrep -f "^sleep 9876[5]"')),
 'a file of the system (Mousepad)': ('Mousepad admin', 'mousepad', [], system_file, lambda: sh('sudo -n cat /etc/pc-exam.conf').split() == 'first line second line'.split()),
 'a printer (system-config-printer)': ('system-config-printer admin', 'system-config-printer', [], printer, lambda: 'ipp://10.0.0.9/ipp/print' in sh('lpstat -v HP-LaserJet')),
}
if __name__ == '__main__':
    if sys.platform != 'linux' or subprocess.run(['sudo', '-n', 'true'], capture_output=True).returncode: sys.exit(print('left out: this is for a Linux computer that nobody uses, with free rights'))
    zone = sh('cat /etc/timezone') or 'Etc/UTC'; had = sh('sudo -n ls /etc/sudoers.d | grep -x pc-$(id -un)'); had or print(pc('admin', 'on')[1].strip()[:200])  # the last two ask the system themselves whether this person may do that
    try: bad = exam(JOBS)
    finally: had or pc('admin', 'off'); LOOP and sh(f'sudo -n losetup -d {LOOP[0]}'); sh(f'sudo -n apt-get purge -y --autoremove cowsay; sudo -n userdel -r tperson; sudo -n timedatectl set-timezone {zone}; sudo -n rm -f /etc/pc-exam.conf; sudo -n lpadmin -x HP-LaserJet; sudo -n pkill -f "^sleep 9876[5]"')
    sys.exit(bad)
