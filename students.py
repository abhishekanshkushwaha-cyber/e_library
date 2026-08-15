# ==========================================
# students.py
# E-Library Management System
# Student Management with Active Search (MongoDB)
# ==========================================

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bson.objectid import ObjectId
from bson.errors import InvalidId
import tkinter as tk
from tkinter import messagebox, ttk

from database import get_connection

# ---------------- MongoDB Connection ---------------- #

db = get_connection()
students_collection = db["students"]


class StudentWindow:

  def __init__(self, root):
    self.root = root
    self.root.title("Student Management")
    self.root.geometry("1200x650")
    self.root.configure(bg="white")

    # ================= Variables =================

    self.name_var = tk.StringVar()
    self.roll_var = tk.StringVar()
    self.course_var = tk.StringVar()
    self.mobile_var = tk.StringVar()
    self.email_var = tk.StringVar()

    # Search Variable
    self.search_var = tk.StringVar()
    self.selected_id = None  # Holds MongoDB _id

    # ================= Title =================

    tk.Label(
        root,
        text="Student Management",
        bg="#003366",
        fg="white",
        font=("Arial", 20, "bold"),
        pady=10,
    ).pack(fill="x")

    # ================= Left Frame (Inputs) =================

    left = tk.Frame(root, bd=2, relief="groove")
    left.place(x=10, y=60, width=420, height=570)

    labels = ["Student Name", "Roll Number", "Course", "Mobile", "Email"]

    variables = [
        self.name_var,
        self.roll_var,
        self.course_var,
        self.mobile_var,
        self.email_var,
    ]

    for i in range(len(labels)):
      tk.Label(left, text=labels[i], font=("Arial", 11, "bold")).grid(
          row=i, column=0, padx=10, pady=15, sticky="w"
      )

      tk.Entry(
          left, textvariable=variables[i], width=25, font=("Arial", 11)
      ).grid(row=i, column=1, padx=10, pady=15)

    # ================= Action Buttons =================

    btnFrame = tk.Frame(left)
    btnFrame.grid(row=6, columnspan=2, pady=30)

    tk.Button(
        btnFrame,
        text="Add",
        width=10,
        bg="green",
        fg="white",
        font=("Arial", 10, "bold"),
        command=self.add_student,
    ).grid(row=0, column=0, padx=5)

    tk.Button(
        btnFrame,
        text="Update",
        width=10,
        bg="blue",
        fg="white",
        font=("Arial", 10, "bold"),
        command=self.update_student,
    ).grid(row=0, column=1, padx=5)

    tk.Button(
        btnFrame,
        text="Delete",
        width=10,
        bg="red",
        fg="white",
        font=("Arial", 10, "bold"),
        command=self.delete_student,
    ).grid(row=0, column=2, padx=5)

    tk.Button(
        btnFrame,
        text="Clear",
        width=10,
        font=("Arial", 10, "bold"),
        command=self.clear,
    ).grid(row=0, column=3, padx=5)

    # ================= Right Frame (Table & Search) =================

    right = tk.Frame(root, bd=2, relief="groove")
    right.place(x=440, y=60, width=740, height=570)

    # Search Bar Section
    searchFrame = tk.Frame(right, pady=10)
    searchFrame.pack(fill="x")

    tk.Label(
        searchFrame, text="Search Student Name:", font=("Arial", 11, "bold")
    ).pack(side="left", padx=10)

    tk.Entry(
        searchFrame, textvariable=self.search_var, width=25, font=("Arial", 11)
    ).pack(side="left", padx=10)

    tk.Button(
        searchFrame,
        text="Search",
        bg="#003366",
        fg="white",
        width=10,
        font=("Arial", 9, "bold"),
        command=self.search_student,
    ).pack(side="left", padx=5)

    tk.Button(
        searchFrame,
        text="Show All",
        bg="gray",
        fg="white",
        width=10,
        font=("Arial", 9, "bold"),
        command=self.load_students,
    ).pack(side="left", padx=5)

    # Treeview Table
    columns = ("ID", "Name", "Roll No", "Course", "Mobile", "Email")

    self.tree = ttk.Treeview(right, columns=columns, show="headings")

    for col in columns:
      self.tree.heading(col, text=col)
      self.tree.column(col, width=110)

    scrollbar = ttk.Scrollbar(
        right, orient="vertical", command=self.tree.yview
    )
    self.tree.configure(yscrollcommand=scrollbar.set)

    self.tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    self.tree.bind("<ButtonRelease-1>", self.get_data)

    # App Start hone par data load karein
    self.load_students()

  # ==========================================
  # Helper
  # ==========================================

  def to_object_id(self, value):
    try:
      return ObjectId(str(value))
    except (InvalidId, TypeError):
      return None

  # ==========================================
  # Clear Inputs Logic
  # ==========================================

  def clear(self):
    self.selected_id = None
    self.name_var.set("")
    self.roll_var.set("")
    self.course_var.set("")
    self.mobile_var.set("")
    self.email_var.set("")

  # ==========================================
  # Load All Students from MongoDB
  # ==========================================

  def load_students(self):
    self.search_var.set("")
    self.tree.delete(*self.tree.get_children())
    try:
      rows = students_collection.find()
      for row in rows:
        self.tree.insert(
            "",
            tk.END,
            values=(
                str(row["_id"]),
                row.get("name", ""),
                row.get("roll", ""),
                row.get("course", ""),
                row.get("mobile", ""),
                row.get("email", ""),
            ),
        )
    except Exception as es:
      messagebox.showerror("Error", f"Error loading data: {str(es)}")

  # ==========================================
  # Search Function (MongoDB Regex)
  # ==========================================

  def search_student(self):
    query = self.search_var.get().strip()
    if query == "":
      messagebox.showwarning(
          "Warning", "Please enter a student name to search!"
      )
      return

    self.tree.delete(*self.tree.get_children())
    try:
      # Case-insensitive regex search in MongoDB
      rows = list(
          students_collection.find({"name": {"$regex": query, "$options": "i"}})
      )

      if len(rows) > 0:
        for row in rows:
          self.tree.insert(
              "",
              tk.END,
              values=(
                  str(row["_id"]),
                  row.get("name", ""),
                  row.get("roll", ""),
                  row.get("course", ""),
                  row.get("mobile", ""),
                  row.get("email", ""),
              ),
          )
      else:
        messagebox.showinfo("Not Found", "No student found with this name!")

    except Exception as es:
      messagebox.showerror("Error", f"Error during search: {str(es)}")

  # ==========================================
  # Get Selected Data from Table
  # ==========================================

  def get_data(self, event):
    row = self.tree.focus()
    data = self.tree.item(row)
    values = data["values"]

    if values:
      self.selected_id = values[0]  # Store MongoDB ObjectId String
      self.name_var.set(values[1])
      self.roll_var.set(values[2])
      self.course_var.set(values[3])
      self.mobile_var.set(values[4])
      self.email_var.set(values[5])

  # ==========================================
  # Add Student Logic
  # ==========================================

  def add_student(self):
    if self.name_var.get() == "" or self.roll_var.get() == "":
      messagebox.showerror("Error", "Student Name and Roll No are required!")
      return

    try:
      student_data = {
          "name": self.name_var.get(),
          "roll": self.roll_var.get(),
          "course": self.course_var.get(),
          "mobile": self.mobile_var.get(),
          "email": self.email_var.get(),
      }

      students_collection.insert_one(student_data)

      messagebox.showinfo("Success", "Student Added Successfully!")
      self.load_students()
      self.clear()

    except Exception as es:
      messagebox.showerror("Error", f"Error due to: {str(es)}")

  # ==========================================
  # Update Student Logic
  # ==========================================

  def update_student(self):
    if self.selected_id is None:
      messagebox.showerror(
          "Error", "Please select a student from the table to update!"
      )
      return

    try:
      students_collection.update_one(
          {"_id": self.to_object_id(self.selected_id)},
          {
              "$set": {
                  "name": self.name_var.get(),
                  "roll": self.roll_var.get(),
                  "course": self.course_var.get(),
                  "mobile": self.mobile_var.get(),
                  "email": self.email_var.get(),
              }
          },
      )

      messagebox.showinfo("Success", "Student Updated Successfully!")
      self.load_students()
      self.clear()

    except Exception as es:
      messagebox.showerror("Error", f"Error due to: {str(es)}")

  # ==========================================
  # Delete Student Logic
  # ==========================================

  def delete_student(self):
    if self.selected_id is None:
      messagebox.showerror(
          "Error", "Please select a student from the table to delete!"
      )
      return

    answer = messagebox.askyesno(
        "Confirm Delete", "Are you sure you want to delete this student?"
    )
    if answer:
      try:
        students_collection.delete_one({"_id": self.to_object_id(self.selected_id)})

        messagebox.showinfo("Success", "Student Deleted Successfully!")
        self.load_students()
        self.clear()

      except Exception as es:
        messagebox.showerror("Error", f"Error due to: {str(es)}")


# ==========================================
# Main Execution Block
# ==========================================
if __name__ == "__main__":
  root = tk.Tk()
  app = StudentWindow(root)
  root.mainloop()