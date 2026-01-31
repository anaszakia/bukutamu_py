"""
Script untuk menginisialisasi database
Jalankan script ini untuk membuat database dan tabel
"""

from database import Database
from config import Config

def init_database():
    print("=" * 50)
    print("INISIALISASI DATABASE BUKU TAMU")
    print("=" * 50)
    
    db = Database()
    
    # Create database
    print("\n1. Membuat database...")
    db.create_database()
    
    # Connect to database
    print("\n2. Koneksi ke database...")
    connection = db.connect()
    
    if connection:
        # Create tables
        print("\n3. Membuat tabel...")
        db.create_tables()
        
        print("\n" + "=" * 50)
        print("✅ Database berhasil diinisialisasi!")
        print("=" * 50)
        print(f"\nDatabase: {Config.DB_NAME}")
        print(f"Host: {Config.DB_HOST}:{Config.DB_PORT}")
        print(f"User: {Config.DB_USER}")
        print("\nTabel yang dibuat:")
        print("  - guests")
        print("  - visits")
        print("\n" + "=" * 50)
        
        db.disconnect()
    else:
        print("\n❌ Gagal koneksi ke database!")
        print("Pastikan MySQL sudah berjalan dan konfigurasi di .env sudah benar")

if __name__ == "__main__":
    init_database()
