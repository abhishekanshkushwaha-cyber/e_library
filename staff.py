# ==========================================
# staff.py
# E-Library Management System
# Staff Management (Tkinter + MongoDB)
# ==========================================

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bson.objectid import ObjectId
from bson.errors import InvalidId
import tkinter as tk
from tkinter import messagebox, ttk

from database import get_connection

# ---------------- MongoDB Database Connection ---------------- #

db = get_connection()
staff_collection = db["staff"]

# ---------------- Main Window ---------------- #

root = tk.Tk()
root.title("Staff Management")
root.geometry("950x550")
root.configure(bg="white")

staff_id = ""  # MongoDB me ObjectId hold karega

name_var = tk.StringVar()
designation_var = tk.StringVar()
mobile_var = tk.StringVar()
email_var = tk.StringVar()
address_var = tk.StringVar()
search_var = tk.StringVar()


# ---------------- Functions ---------------- #


def to_object_id(value):
  try:
    return ObjectId(str(value))
  except (InvalidId, TypeError):
    return None


def clear():
  global staff_id
  staff_id = ""

  name_var.set("")
  designation_var.set("")
  mobile_var.set("")
  email_var.set("")
  address_var.set("")


def load_data():
  tree.delete(*tree.get_children())

  documents = staff_collection.find()

  for doc in documents:
    tree.insert(
        "",
        tk.END,
        values=(
            str(doc["_id"]),
            doc.get("name", ""),
            doc.get("designation", ""),
            doc.get("mobile", ""),
            doc.get("email", ""),
            doc.get("address", ""),
        ),
    )


def add_staff():
  if name_var.get().strip() == "":
    messagebox.showerror("Error", "Enter Staff Name")
    return

  staff_data = {
      "name": name_var.get(),
      "designation": designation_var.get(),
      "mobile": mobile_var.get(),
      "email": email_var.get(),
      "address": address_var.get(),
  }

  try:
    staff_collection.insert_one(staff_data)
    messagebox.showinfo("Success", "Staff Added Successfully")
    clear()
    load_data()
  except Exception as e:
    messagebox.showerror("Error", str(e))


def select_data(event):
  global staff_id

  row = tree.focus()
  data = tree.item(row)
  values = data["values"]

  if values:
    staff_id = values[0]

    name_var.set(values[1])
    designation_var.set(values[2])
    mobile_var.set(values[3])
    email_var.set(values[4])
    address_var.set(values[5])


def update_staff():
  global staff_id

  if staff_id == "":
    messagebox.showerror("Error", "Select Staff from list")
    return

  try:
    staff_collection.update_one(
        {"_id": to_object_id(staff_id)},
        {
            "$set": {
                "name": name_var.get(),
                "designation": designation_var.get(),
                "mobile": mobile_var.get(),
                "email": email_var.get(),
                "address": address_var.get(),
            }
        },
    )
    messagebox.showinfo("Success", "Staff Updated Successfully")
    clear()
    load_data()
  except Exception as e:
    messagebox.showerror("Error", str(e))


def delete_staff():
  global staff_id

  if staff_id == "":
    messagebox.showerror("Error", "Select Staff from list")
    return

  answer = messagebox.askyesno("Delete", "Delete Selected Staff?")

  if answer:
    try:
      staff_collection.delete_one({"_id": to_object_id(staff_id)})
      messagebox.showinfo("Success", "Staff Deleted Successfully")
      clear()
      load_data()
    except Exception as e:
      messagebox.showerror("Error", str(e))


def search_staff():
  tree.delete(*tree.get_children())

  query_str = search_var.get()

  documents = staff_collection.find(
      {"name": {"$regex": query_str, "$options": "i"}}
  )

  for doc in documents:
    tree.insert(
        "",
        tk.END,
        values=(
            str(doc["_id"]),
            doc.get("name", ""),
            doc.get("designation", ""),
            doc.get("mobile", ""),
            doc.get("email", ""),
            doc.get("address", ""),
        ),
    )


# ---------------- Title ---------------- #

title = tk.Label(
    root,
    text="Staff Management",
    font=("Arial", 20, "bold"),
    bg="#003366",
    fg="white",
)
title.pack(fill="x")

# ---------------- Left Frame ---------------- #

left = tk.Frame(root, bd=2, relief="groove")
left.place(x=10, y=60, width=360, height=470)

tk.Label(left, text="Staff Name").grid(row=0, column=0, padx=10, pady=10)
tk.Entry(left, textvariable=name_var, width=25).grid(row=0, column=1)

tk.Label(left, text="Designation").grid(row=1, column=0, padx=10, pady=10)
tk.Entry(left, textvariable=designation_var, width=25).grid(row=1, column=1)

tk.Label(left, text="Mobile").grid(row=2, column=0, padx=10, pady=10)
tk.Entry(left, textvariable=mobile_var, width=25).grid(row=2, column=1)

tk.Label(left, text="Email").grid(row=3, column=0, padx=10, pady=10)
tk.Entry(left, textvariable=email_var, width=25).grid(row=3, column=1)

tk.Label(left, text="Address").grid(row=4, column=0, padx=10, pady=10)
tk.Entry(left, textvariable=address_var, width=25).grid(row=4, column=1)

tk.Button(
    left, text="Add", bg="green", fg="white", width=10, command=add_staff
).grid(row=5, column=0, pady=20)

tk.Button(
    left, text="Update", bg="blue", fg="white", width=10, command=update_staff
).grid(row=5, column=1)

tk.Button(
    left, text="Delete", bg="red", fg="white", width=10, command=delete_staff
).grid(row=6, column=0)

tk.Button(left, text="Clear", width=10, command=clear).grid(row=6, column=1)

# ---------------- Right Frame ---------------- #

right = tk.Frame(root, bd=2, relief="groove")
right.place(x=390, y=60, width=540, height=470)

tk.Entry(right, textvariable=search_var, width=30).pack(pady=10)

tk.Button(right, text="Search", command=search_staff).pack()

columns = ("ID", "Name", "Designation", "Mobile", "Email", "Address")

tree = ttk.Treeview(right, columns=columns, show="headings")

for col in columns:
  tree.heading(col, text=col)
  tree.column(col, width=90)

tree.pack(fill="both", expand=True)

tree.bind("<ButtonRelease-1>", select_data)

load_data()

root.mainloop()