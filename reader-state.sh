# says whether the talking screen reader is switched on.   reader-state.sh WHEN
ask() { gdbus call --session --dest org.a11y.Bus --object-path /org/a11y/bus --method org.freedesktop.DBus.Properties.Get org.a11y.Status $1 2>&1 | tail -1; }
echo "READER $1: ScreenReaderEnabled $(ask ScreenReaderEnabled) IsEnabled $(ask IsEnabled) key $(gsettings get org.gnome.desktop.a11y.applications screen-reader-enabled 2>&1 | tail -1) orca $(pgrep -fc '[o]rca')"
