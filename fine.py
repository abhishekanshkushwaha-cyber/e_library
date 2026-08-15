# fine.py
# Simple Library Fine Management (Tkinter + MongoDB)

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
root.title("Fine Management")
root.geometry("900x550")

student_var = tk.StringVar()
book_var = tk.StringVar()
due_var = tk.StringVar()
return_var = tk.StringVar()
fine_var = tk.StringVar()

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
    due_var.set("")
    return_var.set("")
    fine_var.set("")


def calculate_fine():

    try:
        due = datetime.strptime(due_var.get(), "%d-%m-%Y")
        ret = datetime.strptime(return_var.get(), "%d-%m-%Y")

        days = (ret - due).days

        if days > 0:
            fine = days * 5       # ₹5 per day
        else:
            fine = 0

        fine_var.set(str(fine))

    except:
        messagebox.showerror(
            "Error",
            "Date Format : DD-MM-YYYY"
        )


def save_fine():

    calculate_fine()

    db.fine.insert_one({
        "student_name": student_var.get(),
        "book_name": book_var.get(),
        "due_date": due_var.get(),
        "return_date": return_var.get(),
        "fine_amount": fine_var.get(),
    })

    messagebox.showinfo(
        "Success",
        "Fine Saved Successfully"
    )

    clear()

    load_data()


def load_data():

    tree.delete(*tree.get_children())

    rows = db.fine.find()

    for row in rows:
        tree.insert(
            "", tk.END,
            values=(
                str(row["_id"]),
                row.get("student_name", ""),
                row.get("book_name", ""),
                row.get("due_date", ""),
                row.get("return_date", ""),
                row.get("fine_amount", ""),
            ),
        )


def select_data(event):

    global selected_id

    row = tree.focus()

    values = tree.item(row)["values"]

    if values:

        selected_id = values[0]

        student_var.set(values[1])
        book_var.set(values[2])
        due_var.set(values[3])
        return_var.set(values[4])
        fine_var.set(values[5])


def delete_record():

    global selected_id

    if selected_id == "":
        messagebox.showerror("Error", "Select Record")
        return

    db.fine.delete_one({"_id": to_object_id(selected_id)})

    messagebox.showinfo(
        "Success",
        "Record Deleted"
    )

    clear()

    load_data()


# ---------------- TITLE ---------------- #

title = tk.Label(
    root,
    text="Library Fine Management",
    bg="navy",
    fg="white",
    font=("Arial", 18, "bold")
)

title.pack(fill="x")

# ---------------- LEFT FRAME ---------------- #

left = tk.Frame(root)
left.pack(side="left", padx=20, pady=20)

tk.Label(left, text="Student Name").grid(row=0, column=0, pady=8)
tk.Entry(left, textvariable=student_var, width=25).grid(row=0, column=1)

tk.Label(left, text="Book Name").grid(row=1, column=0, pady=8)
tk.Entry(left, textvariable=book_var, width=25).grid(row=1, column=1)

tk.Label(left, text="Due Date").grid(row=2, column=0, pady=8)
tk.Entry(left, textvariable=due_var, width=25).grid(row=2, column=1)

tk.Label(left, text="Return Date").grid(row=3, column=0, pady=8)
tk.Entry(left, textvariable=return_var, width=25).grid(row=3, column=1)

tk.Label(left, text="Fine (₹)").grid(row=4, column=0, pady=8)
tk.Entry(left, textvariable=fine_var, width=25).grid(row=4, column=1)

tk.Button(
    left,
    text="Calculate Fine",
    bg="orange",
    command=calculate_fine
).grid(row=5, column=0, pady=15)

tk.Button(
    left,
    text="Save",
    bg="green",
    fg="white",
    command=save_fine
).grid(row=5, column=1)

tk.Button(
    left,
    text="Delete",
    bg="red",
    fg="white",
    command=delete_record
).grid(row=6, column=0)

tk.Button(
    left,
    text="Clear",
    command=clear
).grid(row=6, column=1)

# ---------------- RIGHT FRAME ---------------- #

right = tk.Frame(root)
right.pack(side="right", padx=20, pady=20)

columns = (
    "ID",
    "Student",
    "Book",
    "Due Date",
    "Return Date",
    "Fine"
)

tree = ttk.Treeview(
    right,
    columns=columns,
    show="headings",
    height=18
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=200 if col == "ID" else 110)

tree.pack()

tree.bind("<ButtonRelease-1>", select_data)

load_data()

root.mainloop()