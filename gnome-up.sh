# inside the container, as root: signs mo in, or out and in again. The environment is left in /home/mo/env
pkill -9 gnome-shell; pkill -9 -u mo; sleep .5; rm -rf /run/systemd/seats; rm -f /run/user/1000/.mutter-Xwaylandauth.* /tmp/.X11-unix/* /tmp/.X[0-9]*-lock /tmp/shell.txt /tmp/pw.txt /tmp/wp.txt
mkdir -p /run/user/1000 /run/dbus; chown mo /run/user/1000; chmod 700 /run/user/1000; pgrep -x dbus-daemon > /dev/null || dbus-daemon --system --fork
cat > /home/mo/up.sh <<'X'
export XDG_RUNTIME_DIR=/run/user/1000 XDG_SESSION_TYPE=wayland XDG_CURRENT_DESKTOP=GNOME LANG=C.UTF-8 HOME=/home/mo
eval "$(dbus-launch --sh-syntax)"; export DBUS_SESSION_BUS_ADDRESS
echo "export XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR XDG_SESSION_TYPE=wayland XDG_CURRENT_DESKTOP=GNOME LANG=C.UTF-8 HOME=/home/mo WAYLAND_DISPLAY=wayland-0 DBUS_SESSION_BUS_ADDRESS='$DBUS_SESSION_BUS_ADDRESS'" > /home/mo/env
(pipewire > /tmp/pw.txt 2>&1 &); sleep .5; (wireplumber > /tmp/wp.txt 2>&1 &)
setsid gnome-shell --headless --virtual-monitor 1280x800 > /tmp/shell.txt 2>&1 &
sleep 9; [ -x /usr/libexec/xdg-desktop-portal ] && WAYLAND_DISPLAY=wayland-0 DISPLAY=$(grep -o "public X11 display :[0-9]*" /tmp/shell.txt | grep -o ":.*") dbus-update-activation-environment --all; ls /run/user/1000 | tr '\n' ' '; tail -4 /tmp/shell.txt; pgrep -a gnome-shell
X
chown mo /home/mo/up.sh; su mo -c 'bash /home/mo/up.sh'
