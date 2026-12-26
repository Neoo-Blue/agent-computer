uname -r; . /etc/os-release; echo "$PRETTY_NAME"; nproc; free -m | head -2; ls -la /dev/dri 2>&1; mkdir -p /tmp/pics
grep -E 'CONFIG_DRM=|CONFIG_DRM_VGEM|CONFIG_DRM_VKMS|CONFIG_UDMABUF' /boot/config-$(uname -r)
sudo modprobe vgem 2>&1; sudo modprobe vkms 2>&1; ls -la /dev/dri 2>&1
if [ ! -e /dev/dri ]; then sudo apt-get update -q > /dev/null; apt-cache policy linux-modules-extra-$(uname -r) | head -4; sudo apt-get install -y -q linux-modules-extra-$(uname -r) 2>&1 | tail -3; sudo modprobe vgem 2>&1; sudo modprobe vkms 2>&1; ls -la /dev/dri 2>&1; fi
apt-cache policy plasma-desktop kwin-wayland 2>/dev/null | head -8
