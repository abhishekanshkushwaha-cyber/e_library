# ==========================================
# database.py
# E-Library Management System
# MongoDB Database
# ==========================================

from pymongo import MongoClient, ASCENDING
from pymongo.errors import ConnectionFailure


# ==========================================
# MONGODB SETTINGS
# ==========================================

MONGO_URI = "mongodb://localhost:27017"
DATABASE_NAME = "library_db"


# ==========================================
# GLOBAL CONNECTION
# ==========================================

_client = None
_db = None


# ==========================================
# GET DATABASE CONNECTION
# ==========================================

def get_connection():

    global _client, _db

    if _client is None:

        try:
            _client = MongoClient(
                MONGO_URI,
                serverSelectionTimeoutMS=5000
            )

            # MongoDB connection test
            _client.admin.command("ping")

            _db = _client[DATABASE_NAME]

        except ConnectionFailure as e:

            print("MongoDB connection failed:")
            print(e)
            raise

    if _db is None:

        _db = _client[DATABASE_NAME]

    return _db


# ==========================================
# GET DATABASE
# ==========================================

def get_db():

    return get_connection()


# ==========================================
# CREATE DATABASE
# ==========================================

def create_database():

    db = get_db()

    # ==========================================
    # ADMIN
    # ==========================================

    db["admin"].create_index(
        "username",
        unique=True
    )

    # ==========================================
    # CATEGORIES
    # ==========================================
    # NOTE: field naam "category_name" hai, "name" nahi — categories.py
    # module aur dashboard.py isi field ka use karte hain. Agar yahan
    # "name" par index banaya jaaye to "category_name" field kabhi
    # unique-check hi nahi hoti aur purani "duplicate key: null" wali
    # error wapas aa jaati hai.

    db["categories"].create_index(
        "category_name",
        unique=True
    )

    # ==========================================
    # AUTHORS
    # ==========================================
    # NOTE: field naam "author_name" hai, "name" nahi.

    db["authors"].create_index(
        "author_name",
        unique=True
    )

    # ==========================================
    # PUBLISHERS
    # ==========================================
    # NOTE: field naam "publisher_name" hai, "name" nahi.

    db["publishers"].create_index(
        "publisher_name",
        unique=True
    )

    # ==========================================
    # BOOKS
    # ==========================================
    # NOTE: field naam "book_name" hai, "title" nahi.

    db["books"].create_index(
        "book_name"
    )

    db["books"].create_index(
        "author"
    )

    db["books"].create_index(
        "category"
    )

    # ==========================================
    # STUDENTS
    # ==========================================

    db["students"].create_index(
        "name"
    )

    db["students"].create_index(
        "mobile"
    )

    # ==========================================
    # STAFF
    # ==========================================

    db["staff"].create_index(
        "name"
    )

    # ==========================================
    # ISSUE BOOKS
    # ==========================================

    db["issue_records"].create_index(
        [("book_id", ASCENDING)]
    )

    db["issue_records"].create_index(
        [("student_id", ASCENDING)]
    )

    # ==========================================
    # FINE
    # ==========================================

    db["fine"].create_index(
        [("issue_id", ASCENDING)]
    )

    # ==========================================
    # RESERVATION
    # ==========================================

    db["reservation"].create_index(
        [("student_id", ASCENDING)]
    )

    db["reservation"].create_index(
        [("book_id", ASCENDING)]
    )

    # ==========================================
    # ACTIVITY LOG
    # ==========================================

    db["activity_log"].create_index(
        [("username", ASCENDING)]
    )

    # ==========================================
    # DEFAULT ADMIN
    # ==========================================

    existing_admin = db["admin"].find_one({
        "username": "admin"
    })

    if existing_admin is None:

        db["admin"].insert_one({
            "username": "admin",
            "password": "admin123"
        })


# ==========================================
# TEST DATABASE CONNECTION
# ==========================================

def test_connection():

    try:

        db = get_db()

        db.command("ping")

        return True

    except Exception as e:

        print("MongoDB Error:", e)

        return False


# ==========================================
# CLOSE DATABASE
# ==========================================

def close_connection():

    global _client
    global _db

    if _client is not None:

        _client.close()

        _client = None
        _db = None


# ==========================================
# RUN DIRECTLY
# ==========================================

if __name__ == "__main__":

    try:

        create_database()

        if test_connection():

            print("======================================")
            print(" MongoDB Connected Successfully")
            print("======================================")
            print("Database Name : library_db")
            print()
            print("Default Login")
            print("Username : admin")
            print("Password : admin123")
            print("======================================")

    except Exception as e:

        print("======================================")
        print(" MongoDB Connection Failed")
        print("======================================")
        print(e)