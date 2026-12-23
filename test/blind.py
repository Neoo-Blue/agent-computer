# a program that shows no controls at all, only a drawn picture; writes what happened to it into a file
import sys, tkinter as tk
out = sys.argv[1]; t = tk.Tk(); t.title('Blind App'); t.geometry('420x260+80+80'); c = tk.Canvas(t, bg='white', width=420, height=260); c.pack(); got = ['']
def box(x, y, w, text, color): c.create_rectangle(x, y, x + w, y + 44, fill=color, outline=''); c.create_text(x + w / 2, y + 22, text=text, fill='white', font=('Arial', 16, 'bold')); return x, y, x + w, y + 44
B = {'CONTINUE': box(30, 150, 160, 'CONTINUE', '#1565c0'), 'SEND': box(230, 150, 140, 'SEND', '#c62828')}; label = c.create_text(200, 60, text='typed: ', font=('Arial', 16))
def log(s): open(out, 'a', encoding='utf-8').write(s + '\n')
def click(e):
    for n, (a, b, x, y) in B.items():
        if a <= e.x <= x and b <= e.y <= y: log('clicked ' + n)
def key(e):
    if e.char and e.char.isprintable(): got[0] += e.char; c.itemconfig(label, text='typed: ' + got[0]); log('typed ' + got[0])
c.bind('<Button-1>', click); t.bind('<Key>', key); t.after(240000, t.destroy); t.mainloop()
