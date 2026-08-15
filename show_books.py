from pymongo import MongoClient

# सही डेटाबेस से कनेक्ट करें (जो Compass में दिख रहा है)
client = MongoClient('localhost:27017')
db = client['library_db']          # ← यहाँ 'library_db' डाला (पहले 'books' था)
collection = db['books']            # ← Collection का नाम 'books' ही है

print("\n📚 आपकी लाइब्रेरी की सभी किताबें (library_db से):")
print("=" * 50)

# सारी किताबें निकालें
books = collection.find()

for book in books:
    name = book.get('book_name', 'नाम नहीं')
    author = book.get('author', 'लेखक नहीं')
    qty = book.get('quantity', 0)
    avail = book.get('available', 0)
    
    print(f"📖 {name} - {author} (स्टॉक: {avail}/{qty})")

total = collection.count_documents({})
print("=" * 50)
print(f"✅ कुल {total} किताबें मिलीं!")