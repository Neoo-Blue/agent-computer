# popup.py LOG TITLE TEXT BUTTON..: a window that pushes itself in front, and writes down which button was pressed
import sys, tkinter as tk
log, title, text, *buttons = sys.argv[1:]; t = tk.Tk(); t.title(title); t.attributes('-topmost', True); t.geometry('440x150+160+160'); tk.Label(t, text=text, font=('Arial', 12)).pack(pady=20); f = tk.Frame(t); f.pack()
def pressed(b): open(log, 'a', encoding='utf-8').write(b + '\n'); t.destroy()
for b in buttons: tk.Button(f, text=b, font=('Arial', 11), command=lambda b=b: pressed(b)).pack(side='left', padx=8)
t.after(60000, t.destroy); t.mainloop()
