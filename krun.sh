# as root on a machine of GitHub: signs mo in to Plasma on Wayland, with a screen that is nowhere
id mo >/dev/null 2>&1 || { useradd -m -s /bin/bash -u 1000 mo 2>/dev/null || useradd -m -s /bin/bash mo; echo 'mo ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/mo; }
pkill -9 -u mo; sleep .4; mkdir -p /run/user/1000 /tmp/.X11-unix; chmod 1777 /tmp/.X11-unix; rm -f /tmp/.X11-unix/* /tmp/.X[0-9]*-lock; rm -rf /run/user/1000/*; chown mo:mo /run/user/1000; chmod 700 /run/user/1000
cat > /home/mo/env <<'E'
export HOME=/home/mo USER=mo LOGNAME=mo XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus
export XDG_SESSION_TYPE=wayland XDG_CURRENT_DESKTOP=KDE KDE_FULL_SESSION=true KDE_SESSION_VERSION=6 KDE_APPLICATIONS_AS_SCOPE=0 WAYLAND_DISPLAY=wayland-0 LANG=C.UTF-8 XDG_DATA_DIRS=/usr/local/share:/usr/share XDG_CONFIG_DIRS=/etc/xdg XDG_MENU_PREFIX=plasma- QT_ACCESSIBILITY=1 PATH=/home/mo/.local/bin:/usr/local/bin:/usr/bin:/bin
E
cat > /home/mo/start.sh <<'E'
. /home/mo/env; cd /home/mo; unset WAYLAND_DISPLAY
dbus-daemon --session --address=$DBUS_SESSION_BUS_ADDRESS --nofork --nopidfile > /tmp/dbus.txt 2>&1 &
sleep .6
kwin_wayland --virtual --width 1280 --height 800 --xwayland --no-lockscreen --socket wayland-0 > /tmp/kwin.txt 2>&1 &
for i in $(seq 60); do [ -S $XDG_RUNTIME_DIR/wayland-0 ] && break; sleep .1; done
export WAYLAND_DISPLAY=wayland-0; sleep 1
D=$(grep -ao 'Xwayland.*:[0-9]' /tmp/kwin.txt | tail -1); for i in $(seq 40); do X=$(ls /tmp/.X11-unix 2>/dev/null | head -1); [ -n "$X" ] && break; sleep .1; done; export DISPLAY=:${X#X}; echo "export DISPLAY=$DISPLAY" >> /home/mo/env
dbus-update-activation-environment WAYLAND_DISPLAY DISPLAY XDG_CURRENT_DESKTOP XDG_SESSION_TYPE KDE_FULL_SESSION KDE_SESSION_VERSION XDG_MENU_PREFIX XDG_DATA_DIRS XDG_CONFIG_DIRS QT_ACCESSIBILITY > /dev/null 2>&1
/usr/libexec/at-spi-bus-launcher --launch-immediately > /tmp/atspi.txt 2>&1 &
kded6 > /tmp/kded.txt 2>&1 &
sleep .5; plasmashell > /tmp/plasma.txt 2>&1 &
sleep 5; ps -u mo -o pid,rss,etime,args | cut -c1-110
E
chown -R mo:mo /home/mo; (setsid nohup runuser -u mo -- env -u SUDO_UID -u SUDO_GID -u SUDO_USER -u SUDO_COMMAND bash /home/mo/start.sh > /tmp/start.txt 2>&1 < /dev/null &); for i in $(seq 60); do grep -q PID /tmp/start.txt && break; sleep .5; done; sleep 3; cat /tmp/start.txt; tail -5 /tmp/kwin.txt; tail -3 /tmp/plasma.txt
