# inside the container, as root: the desktop and what the exams need
export DEBIAN_FRONTEND=noninteractive; apt-get update -q > /dev/null; get() { apt-get install -y -q --no-install-recommends "$@" > /tmp/apt.txt 2>&1 || { tail -4 /tmp/apt.txt; return 1; }; tail -1 /tmp/apt.txt; }
get gnome-shell gnome-text-editor nautilus gnome-calculator dbus dbus-user-session dbus-x11 pipewire wireplumber at-spi2-core xwayland libgl1-mesa-dri libegl-mesa0 python3 procps sudo curl ca-certificates fonts-dejavu-core fonts-liberation gsettings-desktop-schemas adwaita-icon-theme libglib2.0-bin python3-gi gir1.2-gtk-3.0 wget xdg-utils
case $1 in first*) python3 /src/gnacts.py;; far|list|list2|false|drag3|editor|crowd2|editor2) ;; basics) curl -sSLo /tmp/chrome.deb https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb; get /tmp/chrome.deb; printf '#!/bin/sh\nexec /usr/bin/google-chrome --no-sandbox "$@"\n' > /usr/local/bin/google-chrome; chmod +x /usr/local/bin/google-chrome;;
*) get gnumeric gimp inkscape audacity kate mousepad; get libgail-common libatk-adaptor || true;; esac
useradd -m mo; mkdir -p /tmp/.X11-unix; chmod 1777 /tmp/.X11-unix; gnome-shell --version
