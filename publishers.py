# ==========================================
# publishers.py
# E-Library Management System
# Publisher Management
# ==========================================

import tkinter as tk
from tkinter import ttk, messagebox
from bson import ObjectId
from bson.errors import InvalidId
from database import get_connection


class PublisherWindow:

    def __init__(self, root):

        self.root = root
        self.root.title("Publisher Management")
        self.root.geometry("750x500")
        self.root.configure(bg="white")

        self.selected_id = None

        # Variables
        self.publisher_name = tk.StringVar()
        self.search_text = tk.StringVar()

        # ---------------- Title ----------------
        title = tk.Label(
            self.root,
            text="Publisher Management",
            font=("Arial", 18, "bold"),
            bg="#003366",
            fg="white",
            pady=10
        )
        title.pack(fill="x")

        # ---------------- Form ----------------
        form = tk.Frame(self.root, bg="white")
        form.pack(pady=15)

        tk.Label(
            form,
            text="Publisher Name",
            font=("Arial", 12, "bold"),
            bg="white"
        ).grid(row=0, column=0, padx=10, pady=10)

        tk.Entry(
            form,
            textvariable=self.publisher_name,
            width=35,
            font=("Arial", 11)
        ).grid(row=0, column=1, padx=10)

        # ---------------- Buttons ----------------
        btn = tk.Frame(self.root, bg="white")
        btn.pack()

        tk.Button(
            btn,
            text="Add",
            width=12,
            bg="green",
            fg="white",
            command=self.add_publisher
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            btn,
            text="Update",
            width=12,
            bg="blue",
            fg="white",
            command=self.update_publisher
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            btn,
            text="Delete",
            width=12,
            bg="red",
            fg="white",
            command=self.delete_publisher
        ).grid(row=0, column=2, padx=5)

        tk.Button(
            btn,
            text="Clear",
            width=12,
            command=self.clear_data
        ).grid(row=0, column=3, padx=5)

        # ---------------- Search ----------------
        search = tk.Frame(self.root, bg="white")
        search.pack(pady=10)

        tk.Entry(
            search,
            textvariable=self.search_text,
            width=30
        ).grid(row=0, column=0, padx=10)

        tk.Button(
            search,
            text="Search",
            command=self.search_publisher
        ).grid(row=0, column=1)

        tk.Button(
            search,
            text="Show All",
            command=self.load_publishers
        ).grid(row=0, column=2, padx=10)

        # ---------------- Table ----------------
        columns = ("ID", "Publisher Name")

        self.tree = ttk.Treeview(
            self.root,
            columns=columns,
            show="headings",
            height=12
        )

        self.tree.heading("ID", text="ID")
        self.tree.heading("Publisher Name", text="Publisher Name")

        self.tree.column("ID", width=220)
        self.tree.column("Publisher Name", width=400)

        self.tree.pack(fill="both", padx=20, pady=10)

        self.tree.bind("<ButtonRelease-1>", self.get_data)

        self.load_publishers()

    # ==========================================
    # Helper
    # ==========================================

    def to_object_id(self, value):
        try:
            return ObjectId(str(value))
        except (InvalidId, TypeError):
            return None

    # ==========================================
    # Add Publisher
    # ==========================================

    def add_publisher(self):

        name = self.publisher_name.get().strip()

        if name == "":
            messagebox.showerror("Error", "Enter Publisher Name")
            return

        try:
            db = get_connection()

            db.publishers.insert_one({"publisher_name": name})

            messagebox.showinfo("Success", "Publisher Added Successfully")

            self.clear_data()
            self.load_publishers()

        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    # ==========================================
    # Load Publishers
    # ==========================================

    def load_publishers(self):

        self.tree.delete(*self.tree.get_children())

        db = get_connection()

        rows = db.publishers.find().sort("_id", -1)

        for row in rows:
            self.tree.insert(
                "", tk.END,
                values=(str(row["_id"]), row.get("publisher_name", ""))
            )

    # ==========================================
    # Select Row
    # ==========================================

    def get_data(self, event):

        row = self.tree.focus()
        values = self.tree.item(row, "values")

        if values:
            self.selected_id = values[0]
            self.publisher_name.set(values[1])

    # ==========================================
    # Update Publisher
    # ==========================================

    def update_publisher(self):

        if self.selected_id is None:
            messagebox.showerror("Error", "Select Publisher")
            return

        db = get_connection()

        db.publishers.update_one(
            {"_id": self.to_object_id(self.selected_id)},
            {"$set": {"publisher_name": self.publisher_name.get()}}
        )

        messagebox.showinfo("Success", "Publisher Updated Successfully")

        self.clear_data()
        self.load_publishers()

    # ==========================================
    # Delete Publisher
    # ==========================================

    def delete_publisher(self):

        if self.selected_id is None:
            messagebox.showerror("Error", "Select Publisher")
            return

        answer = messagebox.askyesno(
            "Confirm Delete",
            "Do you want to delete this publisher?"
        )

        if answer:

            db = get_connection()

            db.publishers.delete_one({"_id": self.to_object_id(self.selected_id)})

            messagebox.showinfo("Success", "Publisher Deleted Successfully")

            self.clear_data()
            self.load_publishers()

    # ==========================================
    # Search Publisher
    # ==========================================

    def search_publisher(self):

        text = self.search_text.get().strip()

        self.tree.delete(*self.tree.get_children())

        db = get_connection()

        rows = db.publishers.find(
            {"publisher_name": {"$regex": text, "$options": "i"}}
        )

        for row in rows:
            self.tree.insert(
                "", tk.END,
                values=(str(row["_id"]), row.get("publisher_name", ""))
            )

    # ==========================================
    # Clear Data
    # ==========================================

    def clear_data(self):

        self.selected_id = None
        self.publisher_name.set("")
        self.search_text.set("")


# ==========================================
# Run File
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()
    app = PublisherWindow(root)
    root.mainloop()