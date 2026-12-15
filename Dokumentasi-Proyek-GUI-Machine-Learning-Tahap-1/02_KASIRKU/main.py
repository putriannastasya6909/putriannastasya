from pathlib import Path
import tkinter as tk

from database import DatabaseManager
from gui.app import KasirApplication


def main():
    base_dir = Path(__file__).resolve().parent
    db = DatabaseManager(base_dir)
    root = tk.Tk()
    KasirApplication(root, db, base_dir)
    root.mainloop()


if __name__ == "__main__":
    main()
