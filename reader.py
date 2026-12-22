import random
import sqlite3
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import database
from session import calculate, make_quiz, quizzes


class Reader:
    def __init__(self, root):
        self.root = root
        path = Path(__file__).with_name("sample_passages.txt")
        self.texts = path.read_text(encoding="utf-8").strip().split("\n\n")
        self.titles = ["The little library", "Saving seeds", "The red canoe"]
        if len(self.texts) != len(self.titles) or not all(x.strip() for x in self.texts):
            raise ValueError("Expected three passages in sample_passages.txt.")
        self.timer = None
        self.speed = tk.IntVar(value=300)
        self.size = tk.IntVar(value=1)

        page = ttk.Frame(root, padding=24)
        page.pack(fill="both", expand=True)
        top = ttk.Frame(page)
        top.pack(fill="x")
        ttk.Label(top, text="Reading practice", font=("Helvetica", 22, "bold")).pack(side="left")
        ttk.Button(top, text="History", command=self.history).pack(side="right")

        row = ttk.Frame(page)
        row.pack(fill="x", pady=(20, 8))
        self.source = ttk.Combobox(row, values=self.titles, state="readonly")
        self.source.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.source.current(0)
        self.source.bind("<<ComboboxSelected>>", self.reset)
        self.import_button = ttk.Button(row, text="Import text", command=self.load)
        self.import_button.pack(side="right")

        settings = ttk.Frame(page)
        settings.pack(fill="x")
        tk.Scale(settings, from_=50, to=1000, resolution=10, orient="horizontal",
                 variable=self.speed, label="Words per minute", highlightthickness=0
                 ).pack(side="left", fill="x", expand=True)
        ttk.Label(settings, text="Words per group").pack(side="left", padx=12)
        self.group = ttk.Combobox(settings, values=(1, 2, 3, 4, 5), width=4,
                                  textvariable=self.size, state="readonly")
        self.group.pack(side="right")

        card = tk.Frame(page, bg="white")
        card.pack(fill="both", expand=True, pady=16)
        self.display = tk.Label(card, bg="white", fg="#163452", wraplength=620)
        self.display.place(relx=.5, rely=.5, anchor="center", relwidth=.98)
        self.answers = ttk.Frame(page)
        self.answers.pack(fill="x")
        self.bar = ttk.Progressbar(page)
        self.bar.pack(fill="x", pady=8)
        self.status = ttk.Label(page, anchor="center")
        self.status.pack(fill="x")

        buttons = ttk.Frame(page)
        buttons.pack(pady=(14, 0))
        self.play = ttk.Button(buttons, width=14, command=self.toggle)
        self.play.pack(side="left", padx=4)
        ttk.Button(buttons, text="Reset", command=self.reset).pack(side="left", padx=4)
        self.reset()

    def load(self):
        file = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All files", "*")])
        if not file:
            return
        path = Path(file)
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as error:
            messagebox.showerror("Cannot read file", str(error))
            return
        if not text.strip():
            messagebox.showwarning("Empty file", "Choose a file containing words.")
            return
        title = path.name
        n = 2
        while title in self.titles:
            title = f"{path.stem} ({n}){path.suffix}"
            n += 1
        self.texts.append(text)
        self.titles.append(title)
        self.source.config(values=self.titles)
        self.source.current(len(self.texts) - 1)
        self.reset()

    def reset(self, event=None):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        self.clear()
        self.source.config(state="readonly")
        self.group.config(state="readonly")
        self.import_button.config(state="normal")
        self.play.config(text="Start", state="normal")
        self.index = self.source.current()
        self.words = self.texts[self.index].split()
        self.pos = 0
        self.bar.config(maximum=len(self.words), value=0)
        self.display.config(text="Ready", font=("Helvetica", 32))
        self.status.config(text=f"{len(self.words)} words")

    def toggle(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
            elapsed = time.monotonic() - self.start
            self.seconds += elapsed
            self.left = max(0, self.left - elapsed * self.rate)
            self.display.config(text="Paused")
            self.play.config(text="Resume")
            return

        if self.pos == 0:
            self.seconds = 0
            self.source.config(state="disabled")
            self.group.config(state="disabled")
            self.import_button.config(state="disabled")
            self.show()
        else:
            self.schedule()

    def schedule(self):
        self.play.config(text="Pause")
        size = 34 if len(self.line) <= 22 else 22
        self.display.config(text=self.line, font=("Helvetica", size))
        self.rate = self.speed.get() / 60
        delay = round(self.left * 1000 / self.rate)
        self.start = time.monotonic()
        self.timer = self.root.after(delay, self.show)

    def show(self):
        if self.timer is not None:
            self.seconds += time.monotonic() - self.start
            self.timer = None
        if self.pos == len(self.words):
            self.play.config(state="disabled", text="Start")
            self.wpm = calculate(self.pos, self.seconds)
            if self.index < len(quizzes):
                self.quiz = quizzes[self.index]
            else:
                self.quiz = make_quiz(self.texts[self.index])
            self.num = 0
            self.score = 0
            self.ask()
            return
        group = self.words[self.pos:self.pos + self.size.get()]
        self.line = " ".join(group)
        self.pos += len(group)
        self.left = len(group)
        self.bar.config(value=self.pos)
        self.status.config(text=f"{self.pos} of {len(self.words)} words")
        self.schedule()

    def clear(self):
        for button in self.answers.winfo_children():
            button.destroy()

    def ask(self):
        self.clear()
        if self.num == len(self.quiz):
            self.finish()
            return
        question, *choices = self.quiz[self.num]
        random.shuffle(choices)
        self.display.config(text=question, font=("Helvetica", 18))
        self.status.config(text=f"Question {self.num + 1} of {len(self.quiz)}")
        for choice in choices:
            button = ttk.Button(self.answers, text=choice, command=lambda x=choice: self.check(x))
            button.pack(side="left", fill="x", expand=True, padx=3)

    def check(self, choice):
        if choice == self.quiz[self.num][1]:
            self.score += 1
        self.num += 1
        self.ask()

    def finish(self):
        total = len(self.quiz)
        result = f"Quiz {self.score}/{total}" if total else "Too few distinct words for a quiz"
        self.reset()
        self.bar.config(value=len(self.words))
        self.display.config(text=f"{self.wpm} WPM\n{result}", font=("Helvetica", 24))
        self.status.config(text=f"{len(self.words)} words in {self.seconds:.1f} seconds")
        try:
            database.save(self.titles[self.index], len(self.words), self.seconds,
                          self.wpm, self.score, total)
        except sqlite3.Error as error:
            messagebox.showerror("Session could not be saved", str(error))

    def history(self):
        if self.timer is not None:
            self.toggle()
        try:
            rows = database.load()
        except sqlite3.Error as error:
            messagebox.showerror("Cannot read history", str(error))
            return
        if not rows:
            messagebox.showinfo("History", "Finish a session to see your results here.")
            return
        window = tk.Toplevel(self.root)
        window.title("Reading history")
        cols = ("Date", "Passage", "Words", "Seconds", "WPM", "Quiz")
        table = ttk.Treeview(window, columns=cols, show="headings")
        for name, width in zip(cols, (170, 200, 70, 80, 70, 60)):
            table.heading(name, text=name)
            table.column(name, width=width, anchor="center")
        scroll = ttk.Scrollbar(window, command=table.yview)
        table.config(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        table.pack(fill="both", expand=True)
        for date, title, words, seconds, wpm, score, total in rows:
            quiz = f"{score}/{total}" if total else "-"
            table.insert("", "end", values=(date, title, words, round(seconds, 1), wpm, quiz))
