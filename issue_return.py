# issue_return.py
# Simple Issue & Return Book System (Tkinter + MongoDB)

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from bson import ObjectId
from bson.errors import InvalidId
from database import get_connection

# ---------------- DATABASE ---------------- #

db = get_connection()

# ---------------- WINDOW ---------------- #

root = tk.Tk()
root.title("Issue / Return Book")
root.geometry("850x500")

student_var = tk.StringVar()
book_var = tk.StringVar()

selected_id = ""

# ---------------- FUNCTIONS ---------------- #

def to_object_id(value):
    try:
        return ObjectId(str(value))
    except (InvalidId, TypeError):
        return None


def clear():
    global selected_id

    selected_id = ""
    student_var.set("")
    book_var.set("")


def load_data():

    tree.delete(*tree.get_children())

    rows = db.issue_books.find()

    for row in rows:
        tree.insert(
            "", tk.END,
            values=(
                str(row["_id"]),
                row.get("student_name", ""),
                row.get("book_name", ""),
                row.get("issue_date", ""),
                row.get("return_date", ""),
                row.get("status", ""),
            ),
        )


def issue_book():

    if student_var.get() == "" or book_var.get() == "":
        messagebox.showerror("Error", "Enter Student and Book Name")
        return

    issue = datetime.now().strftime("%d-%m-%Y")

    db.issue_books.insert_one({
        "student_name": student_var.get(),
        "book_name": book_var.get(),
        "issue_date": issue,
        "return_date": "",
        "status": "Issued",
    })

    messagebox.showinfo("Success", "Book Issued")

    clear()

    load_data()


def select_data(event):

    global selected_id

    row = tree.focus()

    values = tree.item(row)["values"]

    if values:

        selected_id = values[0]

        student_var.set(values[1])
        book_var.set(values[2])


def return_book():

    global selected_id

    if selected_id == "":
        messagebox.showerror("Error", "Select Record")
        return

    ret = datetime.now().strftime("%d-%m-%Y")

    db.issue_books.update_one(
        {"_id": to_object_id(selected_id)},
        {"$set": {"return_date": ret, "status": "Returned"}}
    )

    messagebox.showinfo("Success", "Book Returned")

    clear()

    load_data()


# ---------------- GUI ---------------- #

title = tk.Label(
    root,
    text="Issue / Return Book",
    bg="navy",
    fg="white",
    font=("Arial",18,"bold")
)

title.pack(fill="x")

left = tk.Frame(root)
left.pack(side="left", padx=20, pady=20)

tk.Label(left, text="Student Name").grid(row=0, column=0, pady=10)

tk.Entry(left, textvariable=student_var, width=30).grid(row=0, column=1)

tk.Label(left, text="Book Name").grid(row=1, column=0, pady=10)

tk.Entry(left, textvariable=book_var, width=30).grid(row=1, column=1)

tk.Button(
    left,
    text="Issue Book",
    bg="green",
    fg="white",
    command=issue_book
).grid(row=2, column=0, pady=20)

tk.Button(
    left,
    text="Return Book",
    bg="blue",
    fg="white",
    command=return_book
).grid(row=2, column=1)

tk.Button(
    left,
    text="Clear",
    command=clear
).grid(row=3, column=0, columnspan=2)

# ---------------- TABLE ---------------- #

right = tk.Frame(root)
right.pack(side="right", padx=20, pady=20)

columns = (
    "ID",
    "Student",
    "Book",
    "Issue Date",
    "Return Date",
    "Status"
)

tree = ttk.Treeview(
    right,
    columns=columns,
    show="headings",
    height=15
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=200 if col == "ID" else 100)

tree.pack()

tree.bind("<ButtonRelease-1>", select_data)

load_data()

root.mainloop()