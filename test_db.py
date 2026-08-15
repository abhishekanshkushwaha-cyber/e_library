# test_db.py
from pymongo import MongoClient

try:
    # Localhost से कनेक्ट करने की कोशिश (अगर Atlas है तो URI बदलें)
    client = MongoClient("mongodb://localhost:27017")
    
    # Ping कमांड (सर्वर को जाँचने का सबसे सही तरीका)
    client.admin.command('ping')
    print("✅ MongoDB सर्वर से सफलतापूर्वक कनेक्ट हो गए!")
    
    # सारी डेटाबेस लिस्ट करें
    dbs = client.list_database_names()
    print(f"📂 उपलब्ध डेटाबेस: {dbs}")
    
except Exception as e:
    print(f"❌ कनेक्शन फेल: {e}")
    print("💡 टिप: सुनिश्चित करें कि MongoDB सर्वर चालू है (CMD में 'mongod' टाइप करें)")