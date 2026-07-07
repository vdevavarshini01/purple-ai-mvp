from core.vector_db import populate_database

if __name__ == "__main__":
    print("📚 Starting Vector Database setup...")
    print("(If this is your first time, it will download a small AI model. Please wait!)")
    
    populate_database()
    
    print("✅ Done! Your AI library is ready.")