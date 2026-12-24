# shaky.py LOG: a program that stops answering the first time WORK is pressed, and works after it was started again
import os, sys, time, tkinter as tk
log = sys.argv[1]; t = tk.Tk(); t.title('Shaky App'); t.geometry('420x200+120+120'); c = tk.Canvas(t, bg='white', width=420, height=200); c.pack(); say = lambda s: open(log, 'a', encoding='utf-8').write(s + '\n')
c.create_text(210, 40, text='READY', font=('Arial', 20)); c.create_rectangle(130, 90, 290, 140, fill='#1565c0'); c.create_text(210, 115, text='WORK', fill='white', font=('Arial', 16, 'bold'))
def work(e):
    if not (130 <= e.x <= 290 and 90 <= e.y <= 140): return
    if not os.path.exists(log): say('froze'); time.sleep(120)
    say('worked'); c.create_text(210, 170, text='DONE', font=('Arial', 20))
c.bind('<Button-1>', work); t.after(180000, t.destroy); t.mainloop()
