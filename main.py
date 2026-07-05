from tkinter import *
from tkinter import ttk
import pandas as pd
import random
import os

BACKGROUND_COLOR = "#B1DDC6"
TOTAL_WORDS = 0
current_card = {}
to_learn = []

try:
    data = pd.read_csv("data/words_to_learn.csv")
except FileNotFoundError:
    data = pd.read_csv("data/french_words.csv")

TOTAL_WORDS = len(data)
to_learn = data.to_dict(orient="records")

flip_delay = 3000

def update_stats():
    learned = TOTAL_WORDS - len(to_learn)
    pct = int((learned / TOTAL_WORDS) * 100) if TOTAL_WORDS else 0
    stats.config(text=f"Learned: {learned} | Remaining: {len(to_learn)} | {pct}%")
    progress["value"] = pct

def flip_card(event=None):
    canvas.itemconfig(title, text="English", fill="white")
    canvas.itemconfig(word, text=current_card["English"], fill="white")
    canvas.itemconfig(bg_img, image=back)

def next_card(event=None):
    global current_card, timer
    if not to_learn:
        canvas.itemconfig(title, text="Finished!", fill="black")
        canvas.itemconfig(word, text="🎉", fill="black")
        return
    window.after_cancel(timer)
    current_card = random.choice(to_learn)
    canvas.itemconfig(bg_img, image=front)
    canvas.itemconfig(title, text="French", fill="black")
    canvas.itemconfig(word, text=current_card["French"], fill="black")
    timer = window.after(flip_delay, flip_card)
    update_stats()

def known(event=None):
    if current_card in to_learn:
        to_learn.remove(current_card)
        pd.DataFrame(to_learn).to_csv("data/words_to_learn.csv", index=False)
    next_card()

def reset():
    global to_learn
    if os.path.exists("data/words_to_learn.csv"):
        os.remove("data/words_to_learn.csv")
    df = pd.read_csv("data/french_words.csv")
    to_learn = df.to_dict(orient="records")
    update_stats()
    next_card()

def change_timer(v):
    global flip_delay
    flip_delay = int(v) * 1000

window = Tk()
window.title("Flashy+")
window.config(bg=BACKGROUND_COLOR, padx=40, pady=20)

top = Frame(window, bg=BACKGROUND_COLOR)
top.grid(row=0, column=0, columnspan=2, sticky="ew")

stats = Label(top, bg=BACKGROUND_COLOR, font=("Arial",12,"bold"))
stats.pack(side=LEFT)

progress = ttk.Progressbar(top, length=180, maximum=100)
progress.pack(side=LEFT, padx=10)

timer_var = StringVar(value="3")
OptionMenu(top, timer_var, "2","3","5", command=change_timer).pack(side=LEFT)
Button(top, text="Reset", command=reset).pack(side=LEFT, padx=10)

canvas = Canvas(window,width=800,height=526,bg=BACKGROUND_COLOR,highlightthickness=0)
front = PhotoImage(file="images/card_front.png")
back = PhotoImage(file="images/card_back.png")
bg_img = canvas.create_image(400,263,image=front)
title = canvas.create_text(400,150,font=("Arial",40,"italic"))
word = canvas.create_text(400,263,font=("Arial",60,"bold"))
canvas.grid(row=1,column=0,columnspan=2)

wrong = PhotoImage(file="images/wrong.png")
right = PhotoImage(file="images/right.png")
Button(window,image=wrong,command=next_card,borderwidth=0).grid(row=2,column=0,pady=15)
Button(window,image=right,command=known,borderwidth=0).grid(row=2,column=1,pady=15)

window.bind("<Left>", next_card)
window.bind("<Right>", known)
window.bind("<space>", flip_card)

timer = window.after(flip_delay, flip_card)
update_stats()
next_card()
window.mainloop()
