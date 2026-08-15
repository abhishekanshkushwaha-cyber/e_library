# reports.py
# E-Library Management System
# Reports Module (Tkinter + MongoDB)

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import openpyxl

from database import get_connection

# ---------------- DATABASE ---------------- #

db = get_connection()

# ---------------- FUNCTIONS ---------------- #

def load_books():
    tree.delete(*tree.get_children())

    try:
        rows = db.books.find(
            {},
            {"book_name": 1, "author": 1, "category": 1,
             "publisher": 1, "quantity": 1}
        )

        for row in rows:
            tree.insert(
                "", tk.END,
                values=(
                    str(row["_id"]),
                    row.get("book_name", ""),
                    row.get("author", ""),
                    row.get("category", ""),
                    row.get("publisher", ""),
                    row.get("quantity", ""),
                ),
            )

    except Exception as e:
        messagebox.showerror("Error", str(e))


def export_csv():

    file = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV File", "*.csv")]
    )

    if not file:
        return

    rows = db.books.find(
        {},
        {"book_name": 1, "author": 1, "category": 1,
         "publisher": 1, "quantity": 1}
    )

    with open(file, "w", newline="", encoding="utf-8") as f:

        writer = csv.writer(f)

        writer.writerow([
            "ID",
            "Book Name",
            "Author",
            "Category",
            "Publisher",
            "Quantity"
        ])

        for row in rows:
            writer.writerow([
                str(row["_id"]),
                row.get("book_name", ""),
                row.get("author", ""),
                row.get("category", ""),
                row.get("publisher", ""),
                row.get("quantity", ""),
            ])

    messagebox.showinfo(
        "Success",
        "CSV Report Exported Successfully."
    )


def export_excel():

    file = filedialog.asksaveasfilename(
        defaultextension=".xlsx",
        filetypes=[("Excel File", "*.xlsx")]
    )

    if not file:
        return

    wb = openpyxl.Workbook()

    ws = wb.active
    ws.title = "Books Report"

    ws.append([
        "ID",
        "Book Name",
        "Author",
        "Category",
        "Publisher",
        "Quantity"
    ])

    rows = db.books.find(
        {},
        {"book_name": 1, "author": 1, "category": 1,
         "publisher": 1, "quantity": 1}
    )

    for row in rows:
        ws.append([
            str(row["_id"]),
            row.get("book_name", ""),
            row.get("author", ""),
            row.get("category", ""),
            row.get("publisher", ""),
            row.get("quantity", ""),
        ])

    wb.save(file)

    messagebox.showinfo(
        "Success",
        "Excel Report Exported Successfully."
    )


# ---------------- GUI ---------------- #

root = tk.Tk()
root.title("Library Reports")
root.geometry("950x550")
root.configure(bg="white")

title = tk.Label(
    root,
    text="Library Reports",
    bg="#003366",
    fg="white",
    font=("Arial", 20, "bold"),
    pady=10
)

title.pack(fill="x")

# ---------------- BUTTONS ---------------- #

btn_frame = tk.Frame(root, bg="white")
btn_frame.pack(pady=10)

tk.Button(
    btn_frame,
    text="Refresh",
    bg="blue",
    fg="white",
    width=15,
    command=load_books
).grid(row=0, column=0, padx=10)

tk.Button(
    btn_frame,
    text="Export CSV",
    bg="green",
    fg="white",
    width=15,
    command=export_csv
).grid(row=0, column=1, padx=10)

tk.Button(
    btn_frame,
    text="Export Excel",
    bg="orange",
    fg="white",
    width=15,
    command=export_excel
).grid(row=0, column=2, padx=10)

# ---------------- TREEVIEW ---------------- #

columns = (
    "ID",
    "Book Name",
    "Author",
    "Category",
    "Publisher",
    "Quantity"
)

tree = ttk.Treeview(
    root,
    columns=columns,
    show="headings",
    height=18
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=200 if col == "ID" else 140)

scroll_y = ttk.Scrollbar(
    root,
    orient="vertical",
    command=tree.yview
)

tree.configure(yscrollcommand=scroll_y.set)

tree.pack(side="left", fill="both", expand=True, padx=10, pady=10)
scroll_y.pack(side="right", fill="y")

# ---------------- LOAD DATA ---------------- #

load_books()

root.mainloop()