# ==========================================
# backup_restore.py
# E-Library Management System
# Backup & Restore Database (MongoDB version)
# ==========================================

import tkinter as tk
from tkinter import filedialog, messagebox
import json

from bson.json_util import dumps, loads
from database import get_connection

# Collections that make up the library database — kept in one place so
# backup and restore always cover exactly the same set.
COLLECTIONS = [
    "admin", "categories", "authors", "publishers", "books",
    "students", "staff", "issue_books", "issue_records", "fine",
    "reservation", "activity_log", "settings",
]


# ---------------- BACKUP ---------------- #

def backup_database():

    db = get_connection()

    file = filedialog.asksaveasfilename(
        defaultextension=".json",
        filetypes=[("JSON Backup File", "*.json")],
        initialfile="library_backup.json"
    )

    if not file:
        return

    try:
        backup_data = {}
        for name in COLLECTIONS:
            backup_data[name] = list(db[name].find())

        with open(file, "w", encoding="utf-8") as f:
            # bson.json_util.dumps preserves ObjectId / date types so
            # restore can rebuild documents exactly as they were.
            f.write(dumps(backup_data, indent=2))

        messagebox.showinfo(
            "Success",
            "Database Backup Created Successfully."
        )
    except Exception as e:
        messagebox.showerror("Error", f"Backup failed:\n{e}")


# ---------------- RESTORE ---------------- #

def restore_database():

    file = filedialog.askopenfilename(
        filetypes=[("JSON Backup File", "*.json")]
    )

    if not file:
        return

    confirm = messagebox.askyesno(
        "Confirm Restore",
        "This will replace all current data with the backup's data.\n"
        "Do you want to continue?"
    )
    if not confirm:
        return

    try:
        with open(file, "r", encoding="utf-8") as f:
            backup_data = loads(f.read())

        db = get_connection()

        for name, documents in backup_data.items():
            db[name].delete_many({})
            if documents:
                db[name].insert_many(documents)

        messagebox.showinfo(
            "Success",
            "Database Restored Successfully."
        )
    except Exception as e:
        messagebox.showerror("Error", f"Restore failed:\n{e}")


# ---------------- EXIT ---------------- #

def close_window():
    root.destroy()


# ---------------- GUI ---------------- #

root = tk.Tk()
root.title("Backup & Restore")
root.geometry("450x250")
root.configure(bg="white")
root.resizable(False, False)

title = tk.Label(
    root,
    text="Database Backup & Restore",
    bg="#003366",
    fg="white",
    font=("Arial", 16, "bold"),
    pady=10
)

title.pack(fill="x")

frame = tk.Frame(root, bg="white")
frame.pack(pady=30)

backup_btn = tk.Button(
    frame,
    text="Backup Database",
    width=22,
    bg="green",
    fg="white",
    font=("Arial", 11, "bold"),
    command=backup_database
)

backup_btn.pack(pady=10)

restore_btn = tk.Button(
    frame,
    text="Restore Database",
    width=22,
    bg="orange",
    fg="white",
    font=("Arial", 11, "bold"),
    command=restore_database
)

restore_btn.pack(pady=10)

exit_btn = tk.Button(
    frame,
    text="Exit",
    width=22,
    bg="red",
    fg="white",
    font=("Arial", 11, "bold"),
    command=close_window
)

exit_btn.pack(pady=10)

root.mainloop()