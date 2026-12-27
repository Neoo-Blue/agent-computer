# Plasma 6.6 on Ubuntu 26.04 with a graphics device made of software, and pc in it.   try-kde.sh "basics mouse keys" "more packages"
mkdir -p /tmp/pics; chmod 777 /tmp/pics; exec 2>&1; t0=$(date +%s); said() { echo "##### $(( $(date +%s) - t0 )) s: $*"; }
sudo modprobe vgem; sudo modprobe vkms; sudo chmod a+rw /dev/dri/*
export DEBIAN_FRONTEND=noninteractive; sudo apt-get update -qq > /dev/null
sudo apt-get install -y -qq --no-install-recommends plasma-desktop plasma-workspace kwin-wayland xwayland kate dolphin konsole kcalc systemsettings gwenview okular ark kscreen breeze breeze-icon-theme qt6-wayland dbus dbus-user-session dbus-x11 at-spi2-core fonts-dejavu fonts-noto-core wl-clipboard xclip libgl1-mesa-dri libegl-mesa0 python3-gi gir1.2-gtk-3.0 gir1.2-gtk-4.0 gnumeric mousepad xdg-utils $2 > /tmp/apt.txt; tail -1 /tmp/apt.txt; said "Plasma is installed"; ls /usr/bin/*chrom* /usr/bin/firefox /opt/google 2>/dev/null | head
sudo bash krun.sh > /tmp/krun.txt; said "Plasma runs"
sudo rm -rf /src; sudo cp -r . /src; sudo chmod -R a+rX /src
sudo -u mo env -i PATH=$PATH bash -c '. /home/mo/env; bash /src/reader-state.sh "before pc"'; sudo -u mo env -i PATH=$PATH bash -c 'cd /home/mo; . ./env; sh /src/install.sh > /tmp/install.txt 2>&1; tail -5 /tmp/install.txt'; sudo -u mo env -i PATH=$PATH bash -c '. /home/mo/env; bash /src/reader-state.sh "after installing pc"'; said "pc is installed"
sudo -u mo env -i PATH=$PATH bash /src/kdetrial.sh $1; said "end"
