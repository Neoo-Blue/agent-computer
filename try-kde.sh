# Plasma 6.6 on Ubuntu 26.04 with a graphics device made of software, and pc in it
mkdir -p /tmp/pics; chmod 777 /tmp/pics; exec 2>&1; t0=$(date +%s); said() { echo "##### $(( $(date +%s) - t0 )) s: $*"; }
sudo modprobe vgem; sudo modprobe vkms; sudo chmod a+rw /dev/dri/*; ls -la /dev/dri
export DEBIAN_FRONTEND=noninteractive; sudo apt-get update -qq > /dev/null
sudo apt-get install -y -qq --no-install-recommends plasma-desktop plasma-workspace kwin-wayland xwayland kate dolphin konsole kcalc systemsettings gwenview okular ark kscreen breeze breeze-icon-theme qt6-wayland dbus dbus-user-session dbus-x11 at-spi2-core fonts-dejavu fonts-noto-core wl-clipboard xclip libgl1-mesa-dri libegl-mesa0 python3-gi gir1.2-gtk-3.0 gir1.2-gtk-4.0 gnumeric mousepad > /tmp/apt.txt; tail -2 /tmp/apt.txt; said "Plasma is installed"
getent passwd 1000; id mo 2>/dev/null; sudo bash krun.sh; said "Plasma runs"
u=$(id -u mo); sudo usermod -aG render,video mo; sudo -u mo bash -c '. /home/mo/env; busctl --user call org.kde.KWin /KWin org.kde.KWin supportInformation 2>/dev/null | sed "s/.n/\n/g" | grep -iE "compositing type|opengl|renderer|QPainter" | head' ; tail -5 /tmp/kwin.txt
sudo rm -rf /src; sudo cp -r . /src; sudo chmod -R a+rX /src
sudo -u mo env -u SUDO_USER -u SUDO_UID -u SUDO_COMMAND bash -c 'cd /home/mo; . ./env; sh /src/install.sh > /tmp/install.txt 2>&1; tail -5 /tmp/install.txt; ls /home/mo/.pc'; said "pc is installed"
sudo -u mo env -u SUDO_USER bash /src/kdetrial.sh; said "end"
