# cover.py LOG [top|all]: a window that lies over others and writes down every click it gets. top: it always stays on top; all: it covers the whole screen
import sys, tkinter as tk
log, how = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ''; t = tk.Tk(); t.title('Cover Window'); t.geometry('900x600+40+40'); t.configure(bg='#cfd8dc')
if how == 'top': t.attributes('-topmost', True)
if how == 'all': t.state('zoomed')
t.lift(); t.focus_force(); t.bind('<Button-1>', lambda e: open(log, 'a', encoding='utf-8').write('clicked cover\n')); t.after(60000, t.destroy); t.mainloop()
