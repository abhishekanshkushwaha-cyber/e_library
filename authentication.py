# ==========================================
# authentication.py
# E-Library Management System
# MongoDB Login
# ==========================================

import tkinter as tk
from tkinter import messagebox

from database import get_connection, create_database


class LoginWindow:

    def __init__(self, root, on_login_success=None):

        self.root = root
        self.on_login_success = on_login_success

        # ==========================================
        # DATABASE INITIALIZE
        # ==========================================

        try:
            create_database()
        except Exception as e:
            messagebox.showerror(
                "MongoDB Error",
                f"MongoDB connect nahi ho pa raha.\n\n{e}"
            )
            return

        # ==========================================
        # WINDOW
        # ==========================================

        self.root.title(
            "E-Library Management System - Login"
        )

        self.root.geometry(
            "500x420"
        )

        self.root.resizable(
            False,
            False
        )

        self.root.configure(
            bg="#f0f8ff"
        )

        # ==========================================
        # CENTER WINDOW
        # ==========================================

        width = 500
        height = 420

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)

        self.root.geometry(
            f"{width}x{height}+{x}+{y}"
        )

        # ==========================================
        # HEADER
        # ==========================================

        tk.Label(
            self.root,
            text="E-Library Management System",
            font=("Arial", 20, "bold"),
            bg="#003366",
            fg="white",
            pady=12
        ).pack(
            fill="x"
        )

        # ==========================================
        # LOGIN FRAME
        # ==========================================

        frame = tk.Frame(
            self.root,
            bg="white",
            bd=3,
            relief="ridge"
        )

        frame.place(
            x=70,
            y=90,
            width=360,
            height=280
        )

        # ==========================================
        # TITLE
        # ==========================================

        tk.Label(
            frame,
            text="Admin Login",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(
            pady=10
        )

        # ==========================================
        # USERNAME
        # ==========================================

        tk.Label(
            frame,
            text="Username",
            bg="white",
            font=("Arial", 11)
        ).pack(
            anchor="w",
            padx=25
        )

        self.username = tk.Entry(
            frame,
            font=("Arial", 12)
        )

        self.username.pack(
            fill="x",
            padx=25,
            pady=5
        )

        # ==========================================
        # PASSWORD
        # ==========================================

        tk.Label(
            frame,
            text="Password",
            bg="white",
            font=("Arial", 11)
        ).pack(
            anchor="w",
            padx=25
        )

        self.password = tk.Entry(
            frame,
            show="*",
            font=("Arial", 12)
        )

        self.password.pack(
            fill="x",
            padx=25,
            pady=5
        )

        # ==========================================
        # SHOW PASSWORD
        # ==========================================

        self.show_password = tk.BooleanVar(
            value=False
        )

        tk.Checkbutton(
            frame,
            text="Show Password",
            variable=self.show_password,
            bg="white",
            command=self.toggle_password
        ).pack(
            anchor="w",
            padx=25
        )

        # ==========================================
        # LOGIN BUTTON
        # ==========================================

        tk.Button(
            frame,
            text="Login",
            font=("Arial", 12, "bold"),
            bg="#007acc",
            fg="white",
            width=18,
            command=self.login
        ).pack(
            pady=10
        )

        # ==========================================
        # FORGOT PASSWORD
        # ==========================================

        tk.Button(
            frame,
            text="Forgot Password",
            fg="blue",
            bg="white",
            bd=0,
            cursor="hand2",
            command=self.forgot_password
        ).pack()

        # ==========================================
        # EXIT
        # ==========================================

        tk.Button(
            frame,
            text="Exit",
            font=("Arial", 11),
            bg="red",
            fg="white",
            width=18,
            command=self.root.destroy
        ).pack(
            pady=10
        )

        # ==========================================
        # FOCUS
        # ==========================================

        self.username.focus()

        # ==========================================
        # ENTER KEY
        # ==========================================

        self._return_binding = self.root.bind(
            "<Return>",
            lambda event: self.login()
        )

    # ==========================================
    # SHOW / HIDE PASSWORD
    # ==========================================

    def toggle_password(self):

        if self.show_password.get():

            self.password.config(
                show=""
            )

        else:

            self.password.config(
                show="*"
            )

    # ==========================================
    # FORGOT PASSWORD
    # ==========================================

    def forgot_password(self):

        messagebox.showinfo(
            "Forgot Password",
            "Please contact the Administrator."
        )

    # ==========================================
    # LOGIN
    # ==========================================

    def login(self):

        user = self.username.get().strip()
        pwd = self.password.get().strip()

        # ==========================================
        # EMPTY CHECK
        # ==========================================

        if not user or not pwd:

            messagebox.showerror(
                "Error",
                "Please enter Username and Password."
            )

            return

        try:

            # ==========================================
            # GET MONGODB DATABASE
            # ==========================================

            db = get_connection()

            # ==========================================
            # FIND ADMIN
            # ==========================================

            admin_collection = db["admin"]

            admin = admin_collection.find_one({
                "username": user,
                "password": pwd
            })

            # ==========================================
            # LOGIN SUCCESS
            # ==========================================

            if admin:

                # Remove Enter key binding
                if hasattr(
                    self,
                    "_return_binding"
                ):

                    self.root.unbind(
                        "<Return>",
                        self._return_binding
                    )

                messagebox.showinfo(
                    "Login Successful",
                    f"Welcome {user}"
                )

                # ==========================================
                # OPEN DASHBOARD
                # ==========================================

                if self.on_login_success:

                    self.on_login_success()

            # ==========================================
            # LOGIN FAILED
            # ==========================================

            else:

                messagebox.showerror(
                    "Login Failed",
                    "Invalid Username or Password."
                )

                self.password.delete(
                    0,
                    tk.END
                )

                self.password.focus()

        except Exception as e:

            messagebox.showerror(
                "MongoDB Error",
                f"Database se connection nahi ho pa raha.\n\n{e}"
            )


# ==========================================
# DIRECT TEST
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    LoginWindow(root)

    root.mainloop()