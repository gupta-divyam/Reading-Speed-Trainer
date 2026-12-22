import sqlite3
import tkinter as tk
from tkinter import messagebox

import database
from reader import Reader


def main():
    root = tk.Tk()
    root.title("Offline Speed Reading Trainer")
    root.minsize(740, 540)
    try:
        database.setup()
        Reader(root)
    except (OSError, ValueError, sqlite3.Error) as error:
        messagebox.showerror("Could not start", str(error))
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
