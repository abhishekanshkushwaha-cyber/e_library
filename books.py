# ==========================================
# books.py
# E-Library Management System
# Book Management
# ==========================================

import os
import sys

# Tell Python where the root folder of the project is located
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
from tkinter import ttk, messagebox
from bson import ObjectId
from bson.errors import InvalidId
from database import get_connection


class BookWindow:

    def __init__(self, root):

        self.root = root
        self.root.title("Book Management")
        self.root.geometry("1200x650")
        self.root.configure(bg="white")

        # ================= Variables =================

        self.book_name = tk.StringVar()
        self.author = tk.StringVar()
        self.category = tk.StringVar()
        self.publisher = tk.StringVar()
        self.isbn = tk.StringVar()
        self.quantity = tk.StringVar()
        self.available = tk.StringVar()
        self.shelf = tk.StringVar()

        # ================= Title =================

        tk.Label(
            root,
            text="Book Management",
            bg="#003366",
            fg="white",
            font=("Arial",20,"bold"),
            pady=10
        ).pack(fill="x")

        # ================= Left Frame =================

        left = tk.Frame(root, bd=2, relief="groove")
        left.place(x=10,y=60,width=420,height=570)

        labels = [
            "Book Name",
            "Author",
            "Category",
            "Publisher",
            "ISBN",
            "Quantity",
            "Available",
            "Shelf No"
        ]

        variables = [
            self.book_name,
            self.author,
            self.category,
            self.publisher,
            self.isbn,
            self.quantity,
            self.available,
            self.shelf
        ]

        for i in range(len(labels)):

            tk.Label(
                left,
                text=labels[i],
                font=("Arial",11,"bold")
            ).grid(row=i,column=0,padx=10,pady=10,sticky="w")

            tk.Entry(
                left,
                textvariable=variables[i],
                width=30
            ).grid(row=i,column=1,padx=10,pady=10)

        # ================= Buttons =================

        btnFrame = tk.Frame(left)
        btnFrame.grid(row=9,columnspan=2,pady=20)

        tk.Button(
            btnFrame,
            text="Add",
            width=10,
            bg="green",
            fg="white",
            command=self.add_book
        ).grid(row=0,column=0,padx=5)

        tk.Button(
            btnFrame,
            text="Update",
            width=10,
            bg="blue",
            fg="white",
            command=self.update_book
        ).grid(row=0,column=1,padx=5)

        tk.Button(
            btnFrame,
            text="Delete",
            width=10,
            bg="red",
            fg="white",
            command=self.delete_book
        ).grid(row=0,column=2,padx=5)

        tk.Button(
            btnFrame,
            text="Clear",
            width=10,
            command=self.clear
        ).grid(row=0,column=3,padx=5)

        # ================= Right Frame =================

        right = tk.Frame(root, bd=2, relief="groove")
        right.place(x=440,y=60,width=740,height=570)

        columns = (
            "ID",
            "Book",
            "Author",
            "Category",
            "Publisher",
            "ISBN",
            "Qty",
            "Available",
            "Shelf"
        )

        self.tree = ttk.Treeview(
            right,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.tree.heading(col,text=col)
            self.tree.column(col,width=90 if col != "ID" else 160)

        scrollbar = ttk.Scrollbar(
            right,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left",fill="both",expand=True)
        scrollbar.pack(side="right",fill="y")

        self.tree.bind("<ButtonRelease-1>",self.get_data)

        self.selected_id = None

        self.load_books()

    # ==========================================
    # Helper
    # ==========================================

    def to_object_id(self, value):
        try:
            return ObjectId(str(value))
        except (InvalidId, TypeError):
            return None

    def doc_to_row(self, doc):
        return (
            str(doc["_id"]),
            doc.get("book_name", ""),
            doc.get("author", ""),
            doc.get("category", ""),
            doc.get("publisher", ""),
            doc.get("isbn", ""),
            doc.get("quantity", ""),
            doc.get("available", ""),
            doc.get("shelf", ""),
        )

    # ==========================================
    # Load Books
    # ==========================================

    def load_books(self):

        self.tree.delete(*self.tree.get_children())

        db = get_connection()

        rows = db.books.find()

        for row in rows:
            self.tree.insert("",tk.END,values=self.doc_to_row(row))

    # ==========================================
    # Get Selected Data
    # ==========================================

    def get_data(self, event):

        row = self.tree.focus()

        data = self.tree.item(row)

        values = data["values"]

        if values:
            # Set indices properly to fetch and map correct table columns
            self.selected_id = values[0]

            self.book_name.set(values[1])
            self.author.set(values[2])
            self.category.set(values[3])
            self.publisher.set(values[4])
            self.isbn.set(values[5])
            self.quantity.set(values[6])
            self.available.set(values[7])
            self.shelf.set(values[8])

    # ==========================================
    # Add Book Logic
    # ==========================================

    def add_book(self):
        if self.book_name.get() == "":
            messagebox.showerror("Error", "Book Name is required!")
            return

        try:
            db = get_connection()

            db.books.insert_one({
                "book_name": self.book_name.get(),
                "author": self.author.get(),
                "category": self.category.get(),
                "publisher": self.publisher.get(),
                "isbn": self.isbn.get(),
                "quantity": self.quantity.get(),
                "available": self.available.get(),
                "shelf": self.shelf.get(),
            })

            messagebox.showinfo("Success", "Book Added Successfully!")
            self.load_books() 
            self.clear()      
            
        except Exception as es:
            messagebox.showerror("Error", f"Error due to: {str(es)}")

    # ==========================================
    # Update Book Logic
    # ==========================================

    def update_book(self):
        if self.selected_id is None:
            messagebox.showerror("Error", "Please select a book from the table to update!")
            return

        try:
            db = get_connection()

            db.books.update_one(
                {"_id": self.to_object_id(self.selected_id)},
                {"$set": {
                    "book_name": self.book_name.get(),
                    "author": self.author.get(),
                    "category": self.category.get(),
                    "publisher": self.publisher.get(),
                    "isbn": self.isbn.get(),
                    "quantity": self.quantity.get(),
                    "available": self.available.get(),
                    "shelf": self.shelf.get(),
                }}
            )

            messagebox.showinfo("Success", "Book Updated Successfully!")
            self.load_books()
            self.clear()
            
        except Exception as es:
            messagebox.showerror("Error", f"Error due to: {str(es)}")

    # ==========================================
    # Delete Book Logic
    # ==========================================

    def delete_book(self):
        if self.selected_id is None:
            messagebox.showerror("Error", "Please select a book from the table to delete!")
            return

        op = messagebox.askyesno("Confirm", "Do you really want to delete this book?")
        if op:
            try:
                db = get_connection()

                db.books.delete_one({"_id": self.to_object_id(self.selected_id)})

                messagebox.showinfo("Success", "Book Deleted Successfully!")
                self.load_books()
                self.clear()
                
            except Exception as es:
                messagebox.showerror("Error", f"Error due to: {str(es)}")

    # ==========================================
    # Clear Fields
    # ==========================================

    def clear(self):

        self.book_name.set("")
        self.author.set("")
        self.category.set("")
        self.publisher.set("")
        self.isbn.set("")
        self.quantity.set("")
        self.available.set("")
        self.shelf.set("")

        self.selected_id = None


if __name__=="__main__":

    root = tk.Tk()
    BookWindow(root)
    root.mainloop()