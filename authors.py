# ==========================================
# authors.py
# E-Library Management System
# Author Management
# ==========================================

import tkinter as tk
from tkinter import ttk, messagebox
from bson import ObjectId
from bson.errors import InvalidId
from database import get_connection


class AuthorWindow:

    def __init__(self, root):

        self.root = root
        self.root.title("Author Management")
        self.root.geometry("750x500")
        self.root.configure(bg="white")

        self.selected_id = None

        # Variables
        self.author_name = tk.StringVar()
        self.search_text = tk.StringVar()

        # Title
        tk.Label(
            self.root,
            text="Author Management",
            bg="#003366",
            fg="white",
            font=("Arial",18,"bold"),
            pady=10
        ).pack(fill="x")

        # Form
        form = tk.Frame(self.root,bg="white")
        form.pack(pady=15)

        tk.Label(
            form,
            text="Author Name",
            bg="white",
            font=("Arial",12,"bold")
        ).grid(row=0,column=0,padx=10,pady=10)

        tk.Entry(
            form,
            textvariable=self.author_name,
            width=35,
            font=("Arial",11)
        ).grid(row=0,column=1,padx=10)

        # Buttons
        btn = tk.Frame(self.root,bg="white")
        btn.pack()

        tk.Button(
            btn,
            text="Add",
            width=12,
            bg="green",
            fg="white",
            command=self.add_author
        ).grid(row=0,column=0,padx=5)

        tk.Button(
            btn,
            text="Update",
            width=12,
            bg="blue",
            fg="white",
            command=self.update_author
        ).grid(row=0,column=1,padx=5)

        tk.Button(
            btn,
            text="Delete",
            width=12,
            bg="red",
            fg="white",
            command=self.delete_author
        ).grid(row=0,column=2,padx=5)

        tk.Button(
            btn,
            text="Clear",
            width=12,
            command=self.clear_data
        ).grid(row=0,column=3,padx=5)

        # Search
        search = tk.Frame(self.root,bg="white")
        search.pack(pady=10)

        tk.Entry(
            search,
            textvariable=self.search_text,
            width=30
        ).grid(row=0,column=0,padx=10)

        tk.Button(
            search,
            text="Search",
            command=self.search_author
        ).grid(row=0,column=1)

        tk.Button(
            search,
            text="Show All",
            command=self.load_authors
        ).grid(row=0,column=2,padx=10)

        # Table
        columns=("ID","Author Name")

        self.tree=ttk.Treeview(
            self.root,
            columns=columns,
            show="headings",
            height=12
        )

        self.tree.heading("ID",text="ID")
        self.tree.heading("Author Name",text="Author Name")

        self.tree.column("ID",width=220)
        self.tree.column("Author Name",width=400)

        self.tree.pack(fill="both",padx=20,pady=10)

        self.tree.bind("<ButtonRelease-1>",self.get_data)

        self.load_authors()

    # ---------------- Helper ----------------

    def to_object_id(self, value):
        try:
            return ObjectId(str(value))
        except (InvalidId, TypeError):
            return None

    # ---------------- Add ----------------

    def add_author(self):

        name=self.author_name.get().strip()

        if name=="":
            messagebox.showerror("Error","Enter Author Name")
            return

        try:

            db=get_connection()

            db.authors.insert_one({"author_name": name})

            messagebox.showinfo("Success","Author Added")

            self.clear_data()
            self.load_authors()

        except Exception as e:
            messagebox.showerror("Error",str(e))

    # ---------------- Load ----------------

    def load_authors(self):

        self.tree.delete(*self.tree.get_children())

        db=get_connection()

        rows=db.authors.find().sort("_id", -1)

        for row in rows:
            self.tree.insert(
                "",tk.END,
                values=(str(row["_id"]), row.get("author_name",""))
            )

    # ---------------- Select ----------------

    def get_data(self,event):

        row=self.tree.focus()

        values=self.tree.item(row,"values")

        if values:

            self.selected_id=values[0]
            self.author_name.set(values[1])

    # ---------------- Update ----------------

    def update_author(self):

        if self.selected_id is None:
            messagebox.showerror("Error","Select Author")
            return

        db=get_connection()

        db.authors.update_one(
            {"_id": self.to_object_id(self.selected_id)},
            {"$set": {"author_name": self.author_name.get()}}
        )

        messagebox.showinfo("Success","Author Updated")

        self.clear_data()
        self.load_authors()

    # ---------------- Delete ----------------

    def delete_author(self):

        if self.selected_id is None:
            messagebox.showerror("Error","Select Author")
            return

        ans=messagebox.askyesno(
            "Confirm",
            "Delete selected author?"
        )

        if ans:

            db=get_connection()

            db.authors.delete_one({"_id": self.to_object_id(self.selected_id)})

            messagebox.showinfo("Success","Author Deleted")

            self.clear_data()
            self.load_authors()

    # ---------------- Search ----------------

    def search_author(self):

        text=self.search_text.get().strip()

        self.tree.delete(*self.tree.get_children())

        db=get_connection()

        rows=db.authors.find(
            {"author_name": {"$regex": text, "$options": "i"}}
        )

        for row in rows:
            self.tree.insert(
                "",tk.END,
                values=(str(row["_id"]), row.get("author_name",""))
            )

    # ---------------- Clear ----------------

    def clear_data(self):

        self.selected_id=None
        self.author_name.set("")
        self.search_text.set("")


if __name__=="__main__":

    root=tk.Tk()

    app=AuthorWindow(root)

    root.mainloop()