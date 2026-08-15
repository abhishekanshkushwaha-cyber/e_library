# ==========================================
# dashboard.py
# E-Library Management System
# MongoDB Dashboard
# ==========================================

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

from database import get_connection, create_database


# ==========================================
# SETTINGS
# ==========================================

FINE_PER_DAY = 5


# ==========================================
# DASHBOARD
# ==========================================

class Dashboard:

    def __init__(self, root):

        self.root = root

        # ==========================================
        # DATABASE
        # ==========================================

        try:
            create_database()
            self.db = get_connection()

        except Exception as e:

            messagebox.showerror(
                "MongoDB Error",
                f"MongoDB se connection nahi ho pa raha.\n\n{e}"
            )

            return

        # ==========================================
        # WINDOW
        # ==========================================

        self.root.title(
            "📚 E-Library Management System"
        )

        self.root.geometry(
            "1100x650"
        )

        self.root.minsize(
            900,
            550
        )

        self.root.configure(
            bg="#eef5fb"
        )

        # ==========================================
        # HEADER
        # ==========================================

        self.create_header()

        # ==========================================
        # SIDEBAR
        # ==========================================

        self.create_sidebar()

        # ==========================================
        # CONTENT
        # ==========================================

        self.content_frame = tk.Frame(
            self.root,
            bg="#eef5fb"
        )

        self.content_frame.pack(
            side="right",
            fill="both",
            expand=True
        )

        # ==========================================
        # HOME
        # ==========================================

        self.show_home()

    # ==========================================
    # HEADER
    # ==========================================

    def create_header(self):

        header = tk.Frame(
            self.root,
            bg="#003366",
            height=75
        )

        header.pack(
            side="top",
            fill="x"
        )

        header.pack_propagate(False)

        tk.Label(
            header,
            text="📚 E-Library Management System",
            font=("Arial", 22, "bold"),
            bg="#003366",
            fg="white"
        ).pack(
            side="left",
            padx=25
        )

    # ==========================================
    # SIDEBAR
    # ==========================================

    def create_sidebar(self):

        self.sidebar = tk.Frame(
            self.root,
            bg="#102a43",
            width=220
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="MENU",
            font=("Arial", 16, "bold"),
            bg="#102a43",
            fg="white"
        ).pack(
            pady=20
        )

        buttons = [
            ("🏠  Dashboard", self.show_home),
            ("📚  Books", self.show_books),
            ("📂  Categories", self.show_categories),
            ("✍  Authors", self.show_authors),
            ("👨‍🎓  Students", self.show_students),
            ("📖  Issue / Return", self.show_issue_return),
            ("🔎  Search", self.show_search),
            ("🚪  Logout", self.logout)
        ]

        for text, command in buttons:

            tk.Button(
                self.sidebar,
                text=text,
                font=("Arial", 11, "bold"),
                bg="#163f5f",
                fg="white",
                activebackground="#245b82",
                activeforeground="white",
                relief="flat",
                anchor="w",
                padx=15,
                height=2,
                command=command
            ).pack(
                fill="x",
                padx=10,
                pady=3
            )

    # ==========================================
    # CLEAR CONTENT
    # ==========================================

    def clear_content(self):

        for widget in self.content_frame.winfo_children():
            widget.destroy()

    # ==========================================
    # HOME
    # ==========================================

    def show_home(self):

        self.clear_content()

        # ------------------------------------------
        # Counts
        # ------------------------------------------

        try:

            total_books = 0

            for book in self.db["books"].find():

                try:
                    total_books += int(
                        book.get("quantity", 0)
                    )
                except:
                    pass

            total_students = self.db[
                "students"
            ].count_documents({})

            total_authors = self.db[
                "authors"
            ].count_documents({})

            issued_books = self.db[
                "issue_records"
            ].count_documents({
                "status": "Issued"
            })

            fine_result = list(
                self.db["issue_records"].aggregate([
                    {
                        "$group": {
                            "_id": None,
                            "total": {
                                "$sum": "$fine"
                            }
                        }
                    }
                ])
            )

            total_fine = 0

            if fine_result:

                total_fine = (
                    fine_result[0].get(
                        "total",
                        0
                    ) or 0
                )

        except Exception as e:

            messagebox.showerror(
                "MongoDB Error",
                str(e)
            )

            total_books = 0
            total_students = 0
            total_authors = 0
            issued_books = 0
            total_fine = 0

        available_books = max(
            0,
            total_books - issued_books
        )

        # ==========================================
        # TITLE
        # ==========================================

        tk.Label(
            self.content_frame,
            text="Dashboard",
            font=("Arial", 25, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(
            anchor="w",
            padx=30,
            pady=(25, 15)
        )

        # ==========================================
        # FIRST CARDS
        # ==========================================

        cards_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        cards_frame.pack(
            fill="x",
            padx=20
        )

        self.create_card(
            cards_frame,
            "📚 Total Books",
            total_books,
            0
        )

        self.create_card(
            cards_frame,
            "✅ Available",
            available_books,
            1
        )

        self.create_card(
            cards_frame,
            "📖 Issued",
            issued_books,
            2
        )

        self.create_card(
            cards_frame,
            "👨‍🎓 Students",
            total_students,
            3
        )

        # ==========================================
        # SECOND CARDS
        # ==========================================

        second_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        second_frame.pack(
            fill="x",
            padx=20
        )

        self.create_card(
            second_frame,
            "✍ Authors",
            total_authors,
            0
        )

        self.create_card(
            second_frame,
            "💰 Fine Collection",
            f"₹ {total_fine:.2f}",
            1
        )

        # ==========================================
        # WELCOME
        # ==========================================

        welcome = tk.Frame(
            self.content_frame,
            bg="white",
            bd=1,
            relief="solid"
        )

        welcome.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=20
        )

        tk.Label(
            welcome,
            text="Welcome to E-Library Management System",
            font=("Arial", 20, "bold"),
            bg="white",
            fg="#003366"
        ).pack(
            pady=(30, 10)
        )

        tk.Label(
            welcome,
            text=(
                "Books, Students, Authors aur "
                "Issue / Return records manage karein."
            ),
            font=("Arial", 13),
            bg="white"
        ).pack(
            pady=10
        )

    # ==========================================
    # CARD
    # ==========================================

    def create_card(
        self,
        parent,
        title,
        value,
        column
    ):

        card = tk.Frame(
            parent,
            bg="white",
            bd=1,
            relief="solid",
            width=190,
            height=110
        )

        card.grid(
            row=0,
            column=column,
            padx=8,
            pady=8,
            sticky="nsew"
        )

        card.grid_propagate(False)

        parent.grid_columnconfigure(
            column,
            weight=1
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#555555"
        ).pack(
            pady=(18, 5)
        )

        tk.Label(
            card,
            text=str(value),
            font=("Arial", 22, "bold"),
            bg="white",
            fg="#003366"
        ).pack()

    # ==========================================
    # BOOK MANAGEMENT
    # ==========================================

    def show_books(self):

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="📚 Book Management",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(
            pady=15
        )

        # ==========================================
        # FORM
        # ==========================================

        form = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        form.pack(
            fill="x",
            padx=25
        )

        tk.Label(
            form,
            text="Book Title:"
        ).grid(
            row=0,
            column=0,
            padx=5,
            pady=5
        )

        title_entry = tk.Entry(
            form,
            width=22
        )

        title_entry.grid(
            row=0,
            column=1,
            padx=5
        )

        tk.Label(
            form,
            text="Author:"
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        author_entry = tk.Entry(
            form,
            width=22
        )

        author_entry.grid(
            row=0,
            column=3,
            padx=5
        )

        tk.Label(
            form,
            text="Category:"
        ).grid(
            row=1,
            column=0,
            padx=5,
            pady=8
        )

        category_entry = tk.Entry(
            form,
            width=22
        )

        category_entry.grid(
            row=1,
            column=1,
            padx=5
        )

        tk.Label(
            form,
            text="Quantity:"
        ).grid(
            row=1,
            column=2,
            padx=5
        )

        quantity_entry = tk.Entry(
            form,
            width=22
        )

        quantity_entry.insert(
            0,
            "1"
        )

        quantity_entry.grid(
            row=1,
            column=3,
            padx=5
        )

        # ==========================================
        # TREE
        # ==========================================

        tree_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        tree_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        tree = ttk.Treeview(
            tree_frame,
            columns=(
                "id",
                "title",
                "author",
                "category",
                "quantity"
            ),
            show="headings"
        )

        for col, text in [
            ("id", "ID"),
            ("title", "Book Title"),
            ("author", "Author"),
            ("category", "Category"),
            ("quantity", "Quantity")
        ]:

            tree.heading(
                col,
                text=text
            )

        tree.column(
            "id",
            width=80,
            anchor="center"
        )

        tree.column(
            "title",
            width=200
        )

        tree.column(
            "author",
            width=150
        )

        tree.column(
            "category",
            width=150
        )

        tree.column(
            "quantity",
            width=100,
            anchor="center"
        )

        scrollbar = ttk.Scrollbar(
            tree_frame,
            orient="vertical",
            command=tree.yview
        )

        tree.configure(
            yscrollcommand=scrollbar.set
        )

        tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        # ==========================================
        # LOAD BOOKS
        # ==========================================

        def load_books():

            for item in tree.get_children():

                tree.delete(item)

            try:

                # NOTE: "book_name" field use ho raha hai (books.py module
                # ke schema ke saath match karne ke liye), na ki "title".
                books = self.db[
                    "books"
                ].find().sort(
                    "_id",
                    -1
                )

                for index, book in enumerate(
                    books,
                    start=1
                ):

                    tree.insert(
                        "",
                        "end",
                        iid=str(
                            book["_id"]
                        ),
                        values=(
                            str(
                                book["_id"]
                            )[-8:],
                            book.get(
                                "book_name",
                                ""
                            ),
                            book.get(
                                "author",
                                ""
                            ),
                            book.get(
                                "category",
                                ""
                            ),
                            book.get(
                                "quantity",
                                1
                            )
                        )
                    )

            except Exception as e:

                messagebox.showerror(
                    "MongoDB Error",
                    f"Books load nahi ho pa rahi.\n\n{e}"
                )

        # ==========================================
        # ADD BOOK
        # ==========================================

        def add_book():

            title = title_entry.get().strip()
            author = author_entry.get().strip()
            category = category_entry.get().strip()
            quantity_text = quantity_entry.get().strip()

            if not title:

                messagebox.showwarning(
                    "Warning",
                    "Book Title enter karein."
                )

                title_entry.focus()

                return

            if not author:

                messagebox.showwarning(
                    "Warning",
                    "Author enter karein."
                )

                author_entry.focus()

                return

            if not category:

                messagebox.showwarning(
                    "Warning",
                    "Category enter karein."
                )

                category_entry.focus()

                return

            try:

                quantity = int(
                    quantity_text
                )

            except ValueError:

                messagebox.showerror(
                    "Error",
                    "Quantity me sirf number enter karein."
                )

                quantity_entry.focus()

                return

            if quantity <= 0:

                messagebox.showwarning(
                    "Warning",
                    "Quantity 1 ya usse zyada honi chahiye."
                )

                return

            try:

                # NOTE: "book_name" field use ho raha hai, "title" nahi —
                # taaki books.py module wali collection se schema match
                # kare (dono ek hi "books" collection use karte hain).
                # "available" bhi yahin set kar rahe hain taaki
                # Issue/Return module sahi se kaam kare.
                result = self.db[
                    "books"
                ].insert_one({
                    "book_name": title,
                    "author": author,
                    "category": category,
                    "quantity": quantity,
                    "available": quantity,
                    "created_at": datetime.now()
                })

                # ==========================================
                # ALSO SAVE CATEGORY
                # ==========================================
                # NOTE: "category_name" field use ho raha hai (categories.py
                # module aur unique index isi field par hai). Pehle yahan
                # "name" field set ho raha tha, jisse category_name kabhi
                # set hi nahi hoti thi aur woh implicitly "null" ban jaata
                # tha — dusri baar koi bhi category add karne par unique
                # index par "duplicate key error: category_name: null" aata
                # tha. Yehi asli wajah thi screenshot wali error ki.

                self.db[
                    "categories"
                ].update_one(
                    {"category_name": category},
                    {
                        "$set": {
                            "category_name": category
                        }
                    },
                    upsert=True
                )

                # ==========================================
                # ALSO SAVE AUTHOR
                # ==========================================
                # NOTE: "author_name" field use ho raha hai (authors.py
                # module aur unique index isi field par hai) — pehle "name"
                # set ho raha tha jo authors.py collection se match nahi
                # karta tha.

                self.db[
                    "authors"
                ].update_one(
                    {"author_name": author},
                    {
                        "$set": {
                            "author_name": author
                        }
                    },
                    upsert=True
                )

                load_books()

                title_entry.delete(
                    0,
                    tk.END
                )

                author_entry.delete(
                    0,
                    tk.END
                )

                category_entry.delete(
                    0,
                    tk.END
                )

                quantity_entry.delete(
                    0,
                    tk.END
                )

                quantity_entry.insert(
                    0,
                    "1"
                )

                title_entry.focus()

                messagebox.showinfo(
                    "Success",
                    "Book successfully add ho gayi."
                )

            except Exception as e:

                messagebox.showerror(
                    "Add Book Error",
                    f"Book add nahi ho rahi.\n\n{e}"
                )

        # ==========================================
        # DELETE BOOK
        # ==========================================

        def delete_book():

            selected = tree.selection()

            if not selected:

                messagebox.showwarning(
                    "Warning",
                    "Delete karne ke liye pehle book select karein."
                )

                return

            item = tree.item(
                selected[0]
            )

            values = item.get(
                "values",
                []
            )

            if not values:

                messagebox.showerror(
                    "Error",
                    "Book data nahi mila."
                )

                return

            book_title = values[1]

            confirm = messagebox.askyesno(
                "Confirm Delete",
                f"Kya aap '{book_title}' ko delete karna chahte hain?"
            )

            if not confirm:

                return

            try:

                from bson.objectid import ObjectId

                book_object_id = ObjectId(
                    selected[0]
                )

                # ==========================================
                # CHECK ISSUE RECORD
                # ==========================================

                issue_exists = self.db[
                    "issue_records"
                ].find_one({
                    "book_id": book_object_id
                })

                if issue_exists:

                    messagebox.showwarning(
                        "Cannot Delete",
                        "Ye book Issue / Return record me use ho rahi hai."
                    )

                    return

                # ==========================================
                # DELETE
                # ==========================================

                result = self.db[
                    "books"
                ].delete_one({
                    "_id": book_object_id
                })

                if result.deleted_count == 1:

                    load_books()

                    messagebox.showinfo(
                        "Success",
                        "Book successfully delete ho gayi."
                    )

                else:

                    messagebox.showwarning(
                        "Warning",
                        "Book database me nahi mili."
                    )

            except Exception as e:

                messagebox.showerror(
                    "Delete Book Error",
                    f"Book delete nahi ho rahi.\n\n{e}"
                )

        # ==========================================
        # BUTTONS
        # ==========================================

        button_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        button_frame.pack(
            pady=8
        )

        tk.Button(
            button_frame,
            text="➕ Add Book",
            font=("Arial", 11, "bold"),
            bg="#1976d2",
            fg="white",
            width=16,
            command=add_book
        ).pack(
            side="left",
            padx=6
        )

        tk.Button(
            button_frame,
            text="🗑 Delete Book",
            font=("Arial", 11, "bold"),
            bg="#d32f2f",
            fg="white",
            width=16,
            command=delete_book
        ).pack(
            side="left",
            padx=6
        )

        load_books()

    # ==========================================
    # CATEGORIES
    # ==========================================

    def show_categories(self):

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="📂 Category Management",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(
            pady=20
        )

        form = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        form.pack()

        entry = tk.Entry(
            form,
            width=30
        )

        entry.pack(
            side="left",
            padx=5
        )

        tree = ttk.Treeview(
            self.content_frame,
            columns=("id", "name"),
            show="headings"
        )

        tree.heading(
            "id",
            text="ID"
        )

        tree.heading(
            "name",
            text="Category"
        )

        tree.pack(
            fill="both",
            expand=True,
            padx=50,
            pady=15
        )

        def load():

            for item in tree.get_children():
                tree.delete(item)

            try:

                # NOTE: "category_name" field use ho raha hai, "name" nahi —
                # taaki categories.py module ke saath schema match kare.
                for category in self.db[
                    "categories"
                ].find().sort(
                    "_id",
                    -1
                ):

                    tree.insert(
                        "",
                        "end",
                        values=(
                            str(
                                category["_id"]
                            )[-8:],
                            category.get(
                                "category_name",
                                ""
                            )
                        )
                    )

            except Exception as e:

                messagebox.showerror(
                    "MongoDB Error",
                    str(e)
                )

        def add():

            name = entry.get().strip()

            if not name:

                messagebox.showwarning(
                    "Warning",
                    "Category name enter karein."
                )

                return

            try:

                self.db[
                    "categories"
                ].update_one(
                    {"category_name": name},
                    {
                        "$set": {
                            "category_name": name
                        }
                    },
                    upsert=True
                )

                entry.delete(
                    0,
                    tk.END
                )

                load()

            except Exception as e:

                messagebox.showerror(
                    "Error",
                    str(e)
                )

        tk.Button(
            form,
            text="Add Category",
            bg="#1976d2",
            fg="white",
            command=add
        ).pack(
            side="left"
        )

        load()

    # ==========================================
    # AUTHORS
    # ==========================================

    def show_authors(self):

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="✍ Author Management",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(
            pady=20
        )

        form = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        form.pack()

        entry = tk.Entry(
            form,
            width=30
        )

        entry.pack(
            side="left",
            padx=5
        )

        tree = ttk.Treeview(
            self.content_frame,
            columns=("id", "name"),
            show="headings"
        )

        tree.heading(
            "id",
            text="ID"
        )

        tree.heading(
            "name",
            text="Author"
        )

        tree.pack(
            fill="both",
            expand=True,
            padx=50,
            pady=15
        )

        def load():

            for item in tree.get_children():
                tree.delete(item)

            try:

                # NOTE: "author_name" field use ho raha hai, "name" nahi —
                # taaki authors.py module ke saath schema match kare.
                for author in self.db[
                    "authors"
                ].find().sort(
                    "_id",
                    -1
                ):

                    tree.insert(
                        "",
                        "end",
                        values=(
                            str(
                                author["_id"]
                            )[-8:],
                            author.get(
                                "author_name",
                                ""
                            )
                        )
                    )

            except Exception as e:

                messagebox.showerror(
                    "MongoDB Error",
                    str(e)
                )

        def add():

            name = entry.get().strip()

            if not name:

                messagebox.showwarning(
                    "Warning",
                    "Author name enter karein."
                )

                return

            try:

                self.db[
                    "authors"
                ].update_one(
                    {"author_name": name},
                    {
                        "$set": {
                            "author_name": name
                        }
                    },
                    upsert=True
                )

                entry.delete(
                    0,
                    tk.END
                )

                load()

            except Exception as e:

                messagebox.showerror(
                    "Error",
                    str(e)
                )

        tk.Button(
            form,
            text="Add Author",
            bg="#1976d2",
            fg="white",
            command=add
        ).pack(
            side="left"
        )

        load()

    # ==========================================
    # STUDENTS
    # ==========================================

    def show_students(self):

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="👨‍🎓 Student Management",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(
            pady=20
        )

        form = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        form.pack()

        tk.Label(
            form,
            text="Name:"
        ).grid(
            row=0,
            column=0,
            padx=5
        )

        name_entry = tk.Entry(
            form,
            width=20
        )

        name_entry.grid(
            row=0,
            column=1
        )

        tk.Label(
            form,
            text="Mobile:"
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        mobile_entry = tk.Entry(
            form,
            width=20
        )

        mobile_entry.grid(
            row=0,
            column=3
        )

        tk.Label(
            form,
            text="Email:"
        ).grid(
            row=1,
            column=0,
            padx=5,
            pady=8
        )

        email_entry = tk.Entry(
            form,
            width=20
        )

        email_entry.grid(
            row=1,
            column=1
        )

        tree = ttk.Treeview(
            self.content_frame,
            columns=(
                "id",
                "name",
                "mobile",
                "email"
            ),
            show="headings"
        )

        for col, text in [
            ("id", "ID"),
            ("name", "Name"),
            ("mobile", "Mobile"),
            ("email", "Email")
        ]:

            tree.heading(
                col,
                text=text
            )

            tree.column(
                col,
                width=150
            )

        tree.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        def load():

            for item in tree.get_children():
                tree.delete(item)

            try:

                for student in self.db[
                    "students"
                ].find().sort(
                    "_id",
                    -1
                ):

                    tree.insert(
                        "",
                        "end",
                        values=(
                            str(
                                student["_id"]
                            )[-8:],
                            student.get(
                                "name",
                                ""
                            ),
                            student.get(
                                "mobile",
                                ""
                            ),
                            student.get(
                                "email",
                                ""
                            )
                        )
                    )

            except Exception as e:

                messagebox.showerror(
                    "MongoDB Error",
                    str(e)
                )

        def add_student():

            name = name_entry.get().strip()
            mobile = mobile_entry.get().strip()
            email = email_entry.get().strip()

            if not name:

                messagebox.showwarning(
                    "Warning",
                    "Student name enter karein."
                )

                return

            try:

                self.db[
                    "students"
                ].insert_one({
                    "name": name,
                    "mobile": mobile,
                    "email": email,
                    "created_at": datetime.now()
                })

                name_entry.delete(
                    0,
                    tk.END
                )

                mobile_entry.delete(
                    0,
                    tk.END
                )

                email_entry.delete(
                    0,
                    tk.END
                )

                load()

                messagebox.showinfo(
                    "Success",
                    "Student successfully add ho gaya."
                )

            except Exception as e:

                messagebox.showerror(
                    "Error",
                    str(e)
                )

        tk.Button(
            form,
            text="➕ Add Student",
            bg="#1976d2",
            fg="white",
            command=add_student
        ).grid(
            row=2,
            column=1,
            pady=10
        )

        load()

    # ==========================================
    # ISSUE / RETURN
    # ==========================================

    def show_issue_return(self):

        from bson.objectid import ObjectId

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="📖 Issue / Return",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(
            pady=20
        )

        # ==========================================
        # FORM
        # ==========================================

        form = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        form.pack(
            fill="x",
            padx=25
        )

        tk.Label(
            form,
            text="Student:"
        ).grid(
            row=0,
            column=0,
            padx=5,
            pady=5
        )

        student_combo = ttk.Combobox(
            form,
            width=28,
            state="readonly"
        )

        student_combo.grid(
            row=0,
            column=1,
            padx=5
        )

        tk.Label(
            form,
            text="Book:"
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        book_combo = ttk.Combobox(
            form,
            width=28,
            state="readonly"
        )

        book_combo.grid(
            row=0,
            column=3,
            padx=5
        )

        # id -> label maps, taaki combobox selection se
        # seedha ObjectId nikaal sakein
        student_map = {}
        book_map = {}

        def refresh_dropdowns():

            student_map.clear()
            book_map.clear()

            student_values = []

            for student in self.db["students"].find():

                label = f'{student.get("name", "")} ({str(student["_id"])[-6:]})'

                student_map[label] = student["_id"]

                student_values.append(label)

            student_combo["values"] = student_values

            book_values = []

            for book in self.db["books"].find():

                try:
                    available = int(book.get("available", 0))
                except (TypeError, ValueError):
                    available = 0

                label = (
                    f'{book.get("book_name", "")} '
                    f'(Available: {available}) ({str(book["_id"])[-6:]})'
                )

                book_map[label] = book["_id"]

                book_values.append(label)

            book_combo["values"] = book_values

        # ==========================================
        # TABLE
        # ==========================================

        tree = ttk.Treeview(
            self.content_frame,
            columns=(
                "id",
                "book",
                "student",
                "issue_date",
                "due_date",
                "return_date",
                "status",
                "fine"
            ),
            show="headings"
        )

        for col, text in [
            ("id", "ID"),
            ("book", "Book"),
            ("student", "Student"),
            ("issue_date", "Issue Date"),
            ("due_date", "Due Date"),
            ("return_date", "Return Date"),
            ("status", "Status"),
            ("fine", "Fine")
        ]:

            tree.heading(
                col,
                text=text
            )

            tree.column(
                col,
                width=110
            )

        tree.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=15
        )

        def load():

            for item in tree.get_children():
                tree.delete(item)

            try:

                records = self.db[
                    "issue_records"
                ].find().sort(
                    "_id",
                    -1
                )

                for record in records:

                    book_name = ""

                    student_name = ""

                    book_id = record.get(
                        "book_id"
                    )

                    student_id = record.get(
                        "student_id"
                    )

                    if book_id:

                        book = self.db[
                            "books"
                        ].find_one({
                            "_id": book_id
                        })

                        if book:
                            book_name = book.get(
                                "book_name",
                                ""
                            )

                    if student_id:

                        student = self.db[
                            "students"
                        ].find_one({
                            "_id": student_id
                        })

                        if student:
                            student_name = student.get(
                                "name",
                                ""
                            )

                    tree.insert(
                        "",
                        "end",
                        iid=str(record["_id"]),
                        values=(
                            str(
                                record["_id"]
                            )[-8:],
                            book_name,
                            student_name,
                            record.get(
                                "issue_date",
                                ""
                            ),
                            record.get(
                                "due_date",
                                ""
                            ),
                            record.get(
                                "return_date",
                                ""
                            ),
                            record.get(
                                "status",
                                ""
                            ),
                            record.get(
                                "fine",
                                0
                            )
                        )
                    )

            except Exception as e:

                messagebox.showerror(
                    "MongoDB Error",
                    str(e)
                )

        # ==========================================
        # ISSUE BOOK
        # ==========================================

        def issue_book():

            student_label = student_combo.get()
            book_label = book_combo.get()

            if not student_label or student_label not in student_map:
                messagebox.showwarning("Warning", "Student select karein.")
                return

            if not book_label or book_label not in book_map:
                messagebox.showwarning("Warning", "Book select karein.")
                return

            student_id = student_map[student_label]
            book_id = book_map[book_label]

            try:

                book = self.db["books"].find_one({"_id": book_id})

                if not book:
                    messagebox.showerror("Error", "Book nahi mili.")
                    return

                try:
                    available = int(book.get("available", 0))
                except (TypeError, ValueError):
                    available = 0

                if available <= 0:
                    messagebox.showwarning(
                        "Warning",
                        "Ye book abhi available nahi hai."
                    )
                    return

                issue_date = datetime.now()
                due_date = issue_date + timedelta(days=14)

                self.db["issue_records"].insert_one({
                    "book_id": book_id,
                    "student_id": student_id,
                    "issue_date": issue_date.strftime("%d-%m-%Y"),
                    "due_date": due_date.strftime("%d-%m-%Y"),
                    "return_date": "",
                    "status": "Issued",
                    "fine": 0
                })

                self.db["books"].update_one(
                    {"_id": book_id},
                    {"$set": {"available": available - 1}}
                )

                messagebox.showinfo("Success", "Book Issue ho gayi.")

                refresh_dropdowns()
                load()

            except Exception as e:

                messagebox.showerror(
                    "Issue Error",
                    f"Book issue nahi ho pa rahi.\n\n{e}"
                )

        # ==========================================
        # RETURN BOOK (selected row se)
        # ==========================================

        def return_book():

            selected = tree.selection()

            if not selected:
                messagebox.showwarning(
                    "Warning",
                    "Return karne ke liye pehle ek record table me select karein."
                )
                return

            record_id = selected[0]

            try:

                record = self.db["issue_records"].find_one({
                    "_id": ObjectId(record_id)
                })

                if not record:
                    messagebox.showerror("Error", "Record nahi mila.")
                    return

                if record.get("status") == "Returned":
                    messagebox.showinfo("Info", "Ye book pehle hi return ho chuki hai.")
                    return

                return_date = datetime.now()

                fine = 0

                due_date_str = record.get("due_date", "")

                if due_date_str:

                    try:
                        due_date = datetime.strptime(due_date_str, "%d-%m-%Y")
                        days_late = (return_date - due_date).days

                        if days_late > 0:
                            fine = days_late * FINE_PER_DAY

                    except ValueError:
                        pass

                self.db["issue_records"].update_one(
                    {"_id": ObjectId(record_id)},
                    {
                        "$set": {
                            "return_date": return_date.strftime("%d-%m-%Y"),
                            "status": "Returned",
                            "fine": fine
                        }
                    }
                )

                book_id = record.get("book_id")

                if book_id:

                    book = self.db["books"].find_one({"_id": book_id})

                    if book:
                        self.db["books"].update_one(
                            {"_id": book_id},
                            {"$inc": {"available": 1}}
                        )

                if fine > 0:
                    messagebox.showinfo(
                        "Success",
                        f"Book Return ho gayi. Fine: ₹{fine}"
                    )
                else:
                    messagebox.showinfo("Success", "Book Return ho gayi.")

                refresh_dropdowns()
                load()

            except Exception as e:

                messagebox.showerror(
                    "Return Error",
                    f"Book return nahi ho pa rahi.\n\n{e}"
                )

        # ==========================================
        # BUTTONS
        # ==========================================

        button_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        button_frame.pack(
            pady=8
        )

        tk.Button(
            button_frame,
            text="📖 Issue Book",
            font=("Arial", 11, "bold"),
            bg="#1976d2",
            fg="white",
            width=16,
            command=issue_book
        ).pack(
            side="left",
            padx=6
        )

        tk.Button(
            button_frame,
            text="↩ Return Book",
            font=("Arial", 11, "bold"),
            bg="#2e7d32",
            fg="white",
            width=16,
            command=return_book
        ).pack(
            side="left",
            padx=6
        )

        tk.Button(
            button_frame,
            text="🔄 Refresh",
            font=("Arial", 11, "bold"),
            bg="#607d8b",
            fg="white",
            width=16,
            command=lambda: (refresh_dropdowns(), load())
        ).pack(
            side="left",
            padx=6
        )

        refresh_dropdowns()
        load()

    # ==========================================
    # SEARCH
    # ==========================================

    def show_search(self):

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="🔎 Search Books",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(
            pady=20
        )

        search_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        search_frame.pack()

        entry = tk.Entry(
            search_frame,
            width=40
        )

        entry.pack(
            side="left",
            padx=5
        )

        tree = ttk.Treeview(
            self.content_frame,
            columns=(
                "id",
                "title",
                "author",
                "category",
                "quantity"
            ),
            show="headings"
        )

        for col, text in [
            ("id", "ID"),
            ("title", "Book Title"),
            ("author", "Author"),
            ("category", "Category"),
            ("quantity", "Quantity")
        ]:

            tree.heading(
                col,
                text=text
            )

            tree.column(
                col,
                width=130
            )

        tree.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=20
        )

        def search():

            keyword = entry.get().strip()

            for item in tree.get_children():
                tree.delete(item)

            try:

                if keyword:

                    # NOTE: "book_name" field use ho raha hai, "title" nahi.
                    query = {
                        "$or": [
                            {
                                "book_name": {
                                    "$regex": keyword,
                                    "$options": "i"
                                }
                            },
                            {
                                "author": {
                                    "$regex": keyword,
                                    "$options": "i"
                                }
                            },
                            {
                                "category": {
                                    "$regex": keyword,
                                    "$options": "i"
                                }
                            }
                        ]
                    }

                else:

                    query = {}

                books = self.db[
                    "books"
                ].find(
                    query
                ).sort(
                    "_id",
                    -1
                )

                for book in books:

                    tree.insert(
                        "",
                        "end",
                        values=(
                            str(
                                book["_id"]
                            )[-8:],
                            book.get(
                                "book_name",
                                ""
                            ),
                            book.get(
                                "author",
                                ""
                            ),
                            book.get(
                                "category",
                                ""
                            ),
                            book.get(
                                "quantity",
                                1
                            )
                        )
                    )

            except Exception as e:

                messagebox.showerror(
                    "Search Error",
                    str(e)
                )

        tk.Button(
            search_frame,
            text="🔎 Search",
            bg="#1976d2",
            fg="white",
            command=search
        ).pack(
            side="left"
        )

        entry.bind(
            "<Return>",
            lambda event: search()
        )

    # ==========================================
    # LOGOUT
    # ==========================================

    def logout(self):

        if messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        ):

            self.root.destroy()


# ==========================================
# DIRECT TEST
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    Dashboard(root)

    root.mainloop()