
# ============================================================
# library_manager.py
# E-Library Management System
# Standalone MongoDB Library Manager
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

from pymongo import MongoClient
from bson import ObjectId


# ============================================================
# MONGODB CONFIGURATION
# ============================================================

MONGO_URI = "mongodb://localhost:27017/"
DATABASE_NAME = "library_db"

FINE_PER_DAY = 5


# ============================================================
# DATABASE CONNECTION
# ============================================================

try:
    client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=5000
    )

    client.admin.command("ping")
    db = client[DATABASE_NAME]

    books_collection = db["books"]
    students_collection = db["students"]
    issue_collection = db["issue_records"]
    fine_collection = db["fine"]
    reservation_collection = db["reservation"]

except Exception as e:
    print("MongoDB connection failed:")
    print(e)
    raise


# ============================================================
# MAIN APPLICATION
# ============================================================

class LibraryManager:

    def __init__(self, root):

        self.root = root

        self.root.title("E-Library Management System")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)

        self.create_gui()

        self.load_books()
        self.load_students()
        self.load_issued_books()


    # ========================================================
    # GUI
    # ========================================================

    def create_gui(self):

        title = tk.Label(
            self.root,
            text="E-Library Management System",
            font=("Arial", 24, "bold")
        )

        title.pack(pady=15)

        notebook = ttk.Notebook(self.root)
        notebook.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        # ----------------------------------------------------
        # BOOKS TAB
        # ----------------------------------------------------

        self.books_tab = ttk.Frame(notebook)
        notebook.add(
            self.books_tab,
            text="Books"
        )

        self.create_books_tab()

        # ----------------------------------------------------
        # STUDENTS TAB
        # ----------------------------------------------------

        self.students_tab = ttk.Frame(notebook)
        notebook.add(
            self.students_tab,
            text="Students"
        )

        self.create_students_tab()

        # ----------------------------------------------------
        # ISSUE / RETURN TAB
        # ----------------------------------------------------

        self.issue_tab = ttk.Frame(notebook)
        notebook.add(
            self.issue_tab,
            text="Issue / Return"
        )

        self.create_issue_tab()


    # ========================================================
    # BOOKS TAB
    # ========================================================

    def create_books_tab(self):

        form = ttk.LabelFrame(
            self.books_tab,
            text="Book Management"
        )

        form.pack(
            fill="x",
            padx=10,
            pady=10
        )

        ttk.Label(
            form,
            text="Book Name"
        ).grid(row=0, column=0, padx=5, pady=5)

        self.book_name_entry = ttk.Entry(
            form,
            width=25
        )

        self.book_name_entry.grid(
            row=0,
            column=1,
            padx=5,
            pady=5
        )

        ttk.Label(
            form,
            text="Author"
        ).grid(row=0, column=2, padx=5, pady=5)

        self.book_author_entry = ttk.Entry(
            form,
            width=20
        )

        self.book_author_entry.grid(
            row=0,
            column=3,
            padx=5,
            pady=5
        )

        ttk.Label(
            form,
            text="Category"
        ).grid(row=0, column=4, padx=5, pady=5)

        self.book_category_entry = ttk.Entry(
            form,
            width=20
        )

        self.book_category_entry.grid(
            row=0,
            column=5,
            padx=5,
            pady=5
        )

        ttk.Label(
            form,
            text="Quantity"
        ).grid(row=0, column=6, padx=5, pady=5)

        self.book_quantity_entry = ttk.Entry(
            form,
            width=10
        )

        self.book_quantity_entry.grid(
            row=0,
            column=7,
            padx=5,
            pady=5
        )

        ttk.Button(
            form,
            text="Add Book",
            command=self.add_book
        ).grid(
            row=1,
            column=1,
            padx=5,
            pady=10
        )

        ttk.Button(
            form,
            text="Delete Selected",
            command=self.delete_book
        ).grid(
            row=1,
            column=3,
            padx=5,
            pady=10
        )

        ttk.Button(
            form,
            text="Refresh",
            command=self.load_books
        ).grid(
            row=1,
            column=5,
            padx=5,
            pady=10
        )

        # ----------------------------------------------------
        # BOOK TABLE
        # ----------------------------------------------------

        columns = (
            "id",
            "book_name",
            "author",
            "category",
            "quantity",
            "available"
        )

        self.books_tree = ttk.Treeview(
            self.books_tab,
            columns=columns,
            show="headings"
        )

        headings = {
            "id": "ID",
            "book_name": "Book Name",
            "author": "Author",
            "category": "Category",
            "quantity": "Quantity",
            "available": "Available"
        }

        for column in columns:

            self.books_tree.heading(
                column,
                text=headings[column]
            )

            self.books_tree.column(
                column,
                width=150
            )

        self.books_tree.column(
            "id",
            width=220
        )

        self.books_tree.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )


    # ========================================================
    # ADD BOOK
    # ========================================================

    def add_book(self):

        name = self.book_name_entry.get().strip()
        author = self.book_author_entry.get().strip()
        category = self.book_category_entry.get().strip()
        quantity_text = self.book_quantity_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Warning",
                "Book name enter करें।"
            )
            return

        if not author:
            messagebox.showwarning(
                "Warning",
                "Author enter करें।"
            )
            return

        if not category:
            messagebox.showwarning(
                "Warning",
                "Category enter करें।"
            )
            return

        try:
            quantity = int(quantity_text)

            if quantity <= 0:
                raise ValueError

        except ValueError:

            messagebox.showerror(
                "Error",
                "Quantity सही number में डालें।"
            )

            return

        book = {
            "book_name": name,
            "author": author,
            "category": category,
            "quantity": quantity,
            "available": quantity,
            "created_at": datetime.now()
        }

        books_collection.insert_one(book)

        messagebox.showinfo(
            "Success",
            "Book सफलतापूर्वक MongoDB में save हो गई।"
        )

        self.clear_book_form()
        self.load_books()


    # ========================================================
    # LOAD BOOKS
    # ========================================================

    def load_books(self):

        if not hasattr(self, "books_tree"):
            return

        for item in self.books_tree.get_children():

            self.books_tree.delete(item)

        books = books_collection.find().sort(
            "created_at",
            -1
        )

        for book in books:

            self.books_tree.insert(
                "",
                "end",
                values=(
                    str(book.get("_id", "")),
                    book.get(
                        "book_name",
                        book.get("title", "")
                    ),
                    book.get("author", ""),
                    book.get("category", ""),
                    book.get("quantity", 0),
                    book.get(
                        "available",
                        book.get("quantity", 0)
                    )
                )
            )


    # ========================================================
    # DELETE BOOK
    # ========================================================

    def delete_book(self):

        selected = self.books_tree.selection()

        if not selected:

            messagebox.showwarning(
                "Warning",
                "पहले कोई book select करें।"
            )

            return

        values = self.books_tree.item(
            selected[0],
            "values"
        )

        book_id = values[0]

        confirm = messagebox.askyesno(
            "Confirm",
            "क्या आप इस book को delete करना चाहते हैं?"
        )

        if not confirm:
            return

        try:

            books_collection.delete_one(
                {
                    "_id": ObjectId(book_id)
                }
            )

            messagebox.showinfo(
                "Success",
                "Book delete हो गई।"
            )

            self.load_books()

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )


    # ========================================================
    # CLEAR BOOK FORM
    # ========================================================

    def clear_book_form(self):

        self.book_name_entry.delete(
            0,
            tk.END
        )

        self.book_author_entry.delete(
            0,
            tk.END
        )

        self.book_category_entry.delete(
            0,
            tk.END
        )

        self.book_quantity_entry.delete(
            0,
            tk.END
        )


    # ========================================================
    # STUDENTS TAB
    # ========================================================

    def create_students_tab(self):

        form = ttk.LabelFrame(
            self.students_tab,
            text="Student Management"
        )

        form.pack(
            fill="x",
            padx=10,
            pady=10
        )

        ttk.Label(
            form,
            text="Student Name"
        ).grid(row=0, column=0, padx=5, pady=5)

        self.student_name_entry = ttk.Entry(
            form,
            width=25
        )

        self.student_name_entry.grid(
            row=0,
            column=1,
            padx=5,
            pady=5
        )

        ttk.Label(
            form,
            text="Mobile"
        ).grid(row=0, column=2, padx=5, pady=5)

        self.student_mobile_entry = ttk.Entry(
            form,
            width=20
        )

        self.student_mobile_entry.grid(
            row=0,
            column=3,
            padx=5,
            pady=5
        )

        ttk.Button(
            form,
            text="Add Student",
            command=self.add_student
        ).grid(
            row=0,
            column=4,
            padx=10
        )

        ttk.Button(
            form,
            text="Refresh",
            command=self.load_students
        ).grid(
            row=0,
            column=5,
            padx=10
        )

        columns = (
            "id",
            "name",
            "mobile"
        )

        self.students_tree = ttk.Treeview(
            self.students_tab,
            columns=columns,
            show="headings"
        )

        for column, heading in [
            ("id", "ID"),
            ("name", "Student Name"),
            ("mobile", "Mobile")
        ]:

            self.students_tree.heading(
                column,
                text=heading
            )

            self.students_tree.column(
                column,
                width=250
            )

        self.students_tree.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )


    # ========================================================
    # ADD STUDENT
    # ========================================================

    def add_student(self):

        name = self.student_name_entry.get().strip()
        mobile = self.student_mobile_entry.get().strip()

        if not name:

            messagebox.showwarning(
                "Warning",
                "Student name enter करें।"
            )

            return

        student = {
            "name": name,
            "mobile": mobile,
            "created_at": datetime.now()
        }

        students_collection.insert_one(student)

        messagebox.showinfo(
            "Success",
            "Student MongoDB में save हो गया।"
        )

        self.student_name_entry.delete(
            0,
            tk.END
        )

        self.student_mobile_entry.delete(
            0,
            tk.END
        )

        self.load_students()


    # ========================================================
    # LOAD STUDENTS
    # ========================================================

    def load_students(self):

        if not hasattr(self, "students_tree"):
            return

        for item in self.students_tree.get_children():

            self.students_tree.delete(item)

        students = students_collection.find().sort(
            "created_at",
            -1
        )

        for student in students:

            self.students_tree.insert(
                "",
                "end",
                values=(
                    str(student.get("_id", "")),
                    student.get("name", ""),
                    student.get("mobile", "")
                )
            )


    # ========================================================
    # ISSUE / RETURN TAB
    # ========================================================

    def create_issue_tab(self):

        form = ttk.LabelFrame(
            self.issue_tab,
            text="Issue Book"
        )

        form.pack(
            fill="x",
            padx=10,
            pady=10
        )

        ttk.Label(
            form,
            text="Book ID"
        ).grid(row=0, column=0, padx=5, pady=5)

        self.issue_book_id_entry = ttk.Entry(
            form,
            width=30
        )

        self.issue_book_id_entry.grid(
            row=0,
            column=1,
            padx=5,
            pady=5
        )

        ttk.Label(
            form,
            text="Student ID"
        ).grid(row=0, column=2, padx=5, pady=5)

        self.issue_student_id_entry = ttk.Entry(
            form,
            width=30
        )

        self.issue_student_id_entry.grid(
            row=0,
            column=3,
            padx=5,
            pady=5
        )

        ttk.Button(
            form,
            text="Issue Book",
            command=self.issue_book
        ).grid(
            row=0,
            column=4,
            padx=10
        )

        ttk.Button(
            form,
            text="Refresh",
            command=self.load_issued_books
        ).grid(
            row=0,
            column=5,
            padx=10
        )

        columns = (
            "id",
            "book_id",
            "student_id",
            "issue_date",
            "due_date",
            "return_date",
            "status"
        )

        self.issue_tree = ttk.Treeview(
            self.issue_tab,
            columns=columns,
            show="headings"
        )

        headings = {
            "id": "ID",
            "book_id": "Book ID",
            "student_id": "Student ID",
            "issue_date": "Issue Date",
            "due_date": "Due Date",
            "return_date": "Return Date",
            "status": "Status"
        }

        for column in columns:

            self.issue_tree.heading(
                column,
                text=headings[column]
            )

            self.issue_tree.column(
                column,
                width=150
            )

        self.issue_tree.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        ttk.Button(
            self.issue_tab,
            text="Return Selected Book",
            command=self.return_book
        ).pack(
            pady=10
        )


    # ========================================================
    # ISSUE BOOK
    # ========================================================

    def issue_book(self):

        book_id = self.issue_book_id_entry.get().strip()
        student_id = self.issue_student_id_entry.get().strip()

        if not book_id or not student_id:

            messagebox.showwarning(
                "Warning",
                "Book ID और Student ID दोनों डालें।"
            )

            return

        try:

            book = books_collection.find_one(
                {
                    "_id": ObjectId(book_id)
                }
            )

            student = students_collection.find_one(
                {
                    "_id": ObjectId(student_id)
                }
            )

        except Exception:

            messagebox.showerror(
                "Error",
                "Book ID या Student ID सही नहीं है।"
            )

            return

        if not book:

            messagebox.showerror(
                "Error",
                "Book नहीं मिली।"
            )

            return

        if not student:

            messagebox.showerror(
                "Error",
                "Student नहीं मिला।"
            )

            return

        available = book.get(
            "available",
            book.get("quantity", 0)
        )

        if available <= 0:

            messagebox.showwarning(
                "Warning",
                "यह book अभी उपलब्ध नहीं है।"
            )

            return

        issue_date = datetime.now()
        due_date = issue_date + timedelta(days=14)

        issue_record = {
            "book_id": book["_id"],
            "student_id": student["_id"],
            "issue_date": issue_date,
            "due_date": due_date,
            "return_date": None,
            "status": "issued"
        }

        issue_collection.insert_one(
            issue_record
        )

        books_collection.update_one(
            {
                "_id": book["_id"]
            },
            {
                "$set": {
                    "available": available - 1
                }
            }
        )

        messagebox.showinfo(
            "Success",
            "Book successfully issue हो गई।"
        )

        self.issue_book_id_entry.delete(
            0,
            tk.END
        )

        self.issue_student_id_entry.delete(
            0,
            tk.END
        )

        self.load_books()
        self.load_issued_books()


    # ========================================================
    # LOAD ISSUED BOOKS
    # ========================================================

    def load_issued_books(self):

        if not hasattr(self, "issue_tree"):
            return

        for item in self.issue_tree.get_children():

            self.issue_tree.delete(item)

        records = issue_collection.find().sort(
            "issue_date",
            -1
        )

        for record in records:

            self.issue_tree.insert(
                "",
                "end",
                values=(
                    str(record.get("_id", "")),
                    str(record.get("book_id", "")),
                    str(record.get("student_id", "")),
                    self.format_date(
                        record.get("issue_date")
                    ),
                    self.format_date(
                        record.get("due_date")
                    ),
                    self.format_date(
                        record.get("return_date")
                    ),
                    record.get("status", "")
                )
            )


    # ========================================================
    # RETURN BOOK
    # ========================================================

    def return_book(self):

        selected = self.issue_tree.selection()

        if not selected:

            messagebox.showwarning(
                "Warning",
                "पहले issue record select करें।"
            )

            return

        values = self.issue_tree.item(
            selected[0],
            "values"
        )

        issue_id = values[0]

        try:

            record = issue_collection.find_one(
                {
                    "_id": ObjectId(issue_id)
                }
            )

        except Exception:

            messagebox.showerror(
                "Error",
                "Invalid issue record."
            )

            return

        if not record:

            messagebox.showerror(
                "Error",
                "Issue record नहीं मिला।"
            )

            return

        if record.get("status") == "returned":

            messagebox.showinfo(
                "Info",
                "यह book पहले ही return हो चुकी है।"
            )

            return

        book = books_collection.find_one(
            {
                "_id": record["book_id"]
            }
        )

        return_date = datetime.now()

        due_date = record.get(
            "due_date",
            return_date
        )

        late_days = 0

        if return_date > due_date:

            late_days = (
                return_date.date()
                - due_date.date()
            ).days

        fine_amount = late_days * FINE_PER_DAY

        issue_collection.update_one(
            {
                "_id": record["_id"]
            },
            {
                "$set": {
                    "return_date": return_date,
                    "status": "returned",
                    "fine": fine_amount
                }
            }
        )

        if book:

            available = book.get(
                "available",
                0
            )

            quantity = book.get(
                "quantity",
                available
            )

            if available < quantity:

                books_collection.update_one(
                    {
                        "_id": book["_id"]
                    },
                    {
                        "$set": {
                            "available": available + 1
                        }
                    }
                )

        if fine_amount > 0:

            fine_collection.insert_one(
                {
                    "issue_id": record["_id"],
                    "student_id": record["student_id"],
                    "book_id": record["book_id"],
                    "amount": fine_amount,
                    "days": late_days,
                    "created_at": datetime.now()
                }
            )

        messagebox.showinfo(
            "Book Returned",
            f"Book return हो गई।\nFine: ₹{fine_amount}"
        )

        self.load_books()
        self.load_issued_books()


    # ========================================================
    # FORMAT DATE
    # ========================================================

    @staticmethod
    def format_date(value):

        if not value:
            return ""

        if isinstance(value, datetime):

            return value.strftime(
                "%d-%m-%Y %H:%M"
            )

        return str(value)


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = LibraryManager(root)

    root.mainloop()

