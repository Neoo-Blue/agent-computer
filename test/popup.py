# popup.py LOG TITLE TEXT BUTTON..: a window that pushes itself in front, and writes down which button was pressed
import sys
log, title, text, *buttons = sys.argv[1:]
def note(b): open(log, 'a', encoding='utf-8').write(b + '\n')
try:
    import tkinter as tk; t = tk.Tk(); t.title(title); t.attributes('-topmost', True); t.geometry('440x150+160+160'); tk.Label(t, text=text, font=('Arial', 12)).pack(pady=20); f = tk.Frame(t); f.pack()
    def pressed(b): note(b); t.destroy()
    for b in buttons: tk.Button(f, text=b, font=('Arial', 11), command=lambda b=b: pressed(b)).pack(side='left', padx=8)
    t.after(60000, t.destroy); t.mainloop()
except ImportError:  # most Linux systems have GTK instead
    import gi; gi.require_version('Gtk', '3.0'); from gi.repository import GLib, Gtk
    t = Gtk.Window(title=title); t.set_keep_above(True); t.set_default_size(440, 150); t.move(160, 160); a = Gtk.VBox(spacing=20); f = Gtk.HBox(spacing=8); a.pack_start(Gtk.Label(label=text), True, True, 0); a.pack_start(f, False, False, 0); t.add(a); t.connect('destroy', Gtk.main_quit)
    for b in buttons: k = Gtk.Button(label=b); k.connect('clicked', lambda k, b=b: (note(b), t.destroy())); f.pack_start(k, False, False, 0)
    t.show_all(); t.present(); GLib.timeout_add(60000, t.destroy); Gtk.main()
