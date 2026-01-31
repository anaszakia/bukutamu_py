# Buku Tamu dengan Face Recognition

Backend Python untuk sistem buku tamu dengan fitur pengenalan wajah menggunakan Flask dan MySQL.

## Fitur Utama

✅ **Pengenalan Wajah Otomatis**
- Deteksi wajah tamu dari foto
- Pengenalan tamu yang sudah pernah datang
- Registrasi tamu baru secara otomatis

✅ **Manajemen Data Tamu**
- CRUD (Create, Read, Update, Delete) data tamu
- Pencarian tamu berdasarkan nama, email, atau telepon
- Penyimpanan foto tamu

✅ **Pencatatan Kunjungan**
- Otomatis mencatat setiap kunjungan tamu
- Riwayat kunjungan per tamu
- Laporan kunjungan harian/mingguan

✅ **REST API**
- API endpoints yang lengkap dan mudah digunakan
- Response format JSON
- CORS enabled untuk integrasi frontend

## Teknologi yang Digunakan

- **Python 3.8+**
- **Flask** - Web framework
- **MySQL** - Database
- **face_recognition** - Library pengenalan wajah
- **OpenCV** - Image processing
- **MySQL Connector** - Database connector

## Instalasi

### 1. Clone atau Download Project

```bash
cd e:\laragon\www\bukutamu_py
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**Catatan untuk Windows:**
- Untuk instalasi `face_recognition`, Anda mungkin perlu menginstall `cmake` dan `dlib` terlebih dahulu
- Install Visual C++ Build Tools jika belum ada

### 3. Setup Database MySQL

Pastikan MySQL sudah terinstall dan berjalan. Jika menggunakan Laragon, MySQL sudah tersedia.

### 4. Konfigurasi Environment

Salin file `.env.example` menjadi `.env`:

```bash
copy .env.example .env
```

Edit file `.env` sesuai konfigurasi database Anda:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=
DB_NAME=bukutamu_db
DB_PORT=3306

FLASK_PORT=5000
FLASK_DEBUG=True
```

### 5. Jalankan Aplikasi

```bash
python app.py
```

Aplikasi akan berjalan di `http://localhost:5000`

Database dan tabel akan dibuat otomatis saat aplikasi pertama kali dijalankan.

## Struktur Database

### Tabel `guests`
```sql
- id (INT, Primary Key, Auto Increment)
- name (VARCHAR 255)
- email (VARCHAR 255)
- phone (VARCHAR 50)
- address (TEXT)
- face_encoding (TEXT) - Data encoding wajah dalam format JSON
- photo_path (VARCHAR 500)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

### Tabel `visits`
```sql
- id (INT, Primary Key, Auto Increment)
- guest_id (INT, Foreign Key)
- visit_date (TIMESTAMP)
- notes (TEXT)
```

## API Endpoints

### 1. Home / Info
```
GET /
```
Menampilkan informasi API dan daftar endpoints yang tersedia.

### 2. Pengenalan Wajah
```
POST /api/recognize
Content-Type: multipart/form-data

Body:
- image: file (required)

Response (jika dikenali):
{
  "recognized": true,
  "guest": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "08123456789",
    ...
  },
  "confidence": 95.5,
  "visit_id": 5,
  "message": "Selamat datang kembali, John Doe!"
}

Response (jika belum dikenali):
{
  "recognized": false,
  "message": "Wajah tidak dikenali. Silakan daftar sebagai tamu baru.",
  "face_encoding": [...]
}
```

### 3. Registrasi Tamu Baru
```
POST /api/guest/register
Content-Type: multipart/form-data

Body:
- name: string (required)
- email: string (optional)
- phone: string (optional)
- address: string (optional)
- image: file (required)

Response:
{
  "success": true,
  "message": "Guest registered successfully",
  "guest_id": 1,
  "visit_id": 1
}
```

### 4. Daftar Semua Tamu
```
GET /api/guests

Response:
{
  "success": true,
  "count": 10,
  "guests": [...]
}
```

### 5. Detail Tamu
```
GET /api/guest/<id>

Response:
{
  "success": true,
  "guest": {...}
}
```

### 6. Update Data Tamu
```
PUT /api/guest/<id>
Content-Type: application/json

Body:
{
  "name": "John Doe Updated",
  "email": "newemail@example.com",
  "phone": "08987654321",
  "address": "New Address"
}
```

### 7. Hapus Tamu
```
DELETE /api/guest/<id>

Response:
{
  "success": true,
  "message": "Guest deleted successfully"
}
```

### 8. Daftar Kunjungan
```
GET /api/visits?limit=100

Response:
{
  "success": true,
  "count": 50,
  "visits": [...]
}
```

### 9. Kunjungan per Tamu
```
GET /api/visits/guest/<guest_id>

Response:
{
  "success": true,
  "count": 5,
  "visits": [...]
}
```

### 10. Catat Kunjungan Manual
```
POST /api/visit
Content-Type: application/json

Body:
{
  "guest_id": 1,
  "notes": "Optional notes"
}
```

### 11. Cari Tamu
```
GET /api/search?q=john

Response:
{
  "success": true,
  "count": 3,
  "guests": [...]
}
```

## Cara Penggunaan

### Skenario 1: Tamu Baru Datang

1. Ambil foto tamu menggunakan kamera
2. Kirim foto ke endpoint `/api/recognize`
3. Jika response `recognized: false`, lanjutkan registrasi
4. Kirim data tamu + foto ke `/api/guest/register`
5. Sistem akan menyimpan data dan mencatat kunjungan pertama

### Skenario 2: Tamu Lama Datang

1. Ambil foto tamu menggunakan kamera
2. Kirim foto ke endpoint `/api/recognize`
3. Jika response `recognized: true`, sistem akan:
   - Menampilkan data tamu
   - Otomatis mencatat kunjungan baru
   - Menampilkan pesan selamat datang

## Testing dengan Postman/curl

### Test Registrasi Tamu
```bash
curl -X POST http://localhost:5000/api/guest/register \
  -F "name=John Doe" \
  -F "email=john@example.com" \
  -F "phone=08123456789" \
  -F "image=@path/to/photo.jpg"
```

### Test Pengenalan Wajah
```bash
curl -X POST http://localhost:5000/api/recognize \
  -F "image=@path/to/photo.jpg"
```

### Test Get All Guests
```bash
curl http://localhost:5000/api/guests
```

## Struktur Folder

```
bukutamu_py/
│
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── database.py            # Database connection handler
├── models.py              # Database models (Guest, Visit)
├── face_service.py        # Face recognition service
│
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create from .env.example)
├── .env.example          # Example environment file
├── .gitignore            # Git ignore file
├── README.md             # This file
│
├── uploads/              # Uploaded photos (auto-created)
└── face_encodings/       # Face encodings storage (auto-created)
```

## Troubleshooting

### Error: No module named 'face_recognition'
```bash
pip install cmake
pip install dlib
pip install face_recognition
```

### Error: MySQL Connection Failed
- Pastikan MySQL sudah berjalan
- Cek konfigurasi di file `.env`
- Pastikan database user memiliki permission yang cukup

### Error: No face detected
- Pastikan foto memiliki wajah yang jelas
- Gunakan foto dengan pencahayaan yang cukup
- Hindari foto dengan multiple faces

### Performance Issues
- Ubah model dari "hog" ke "cnn" di `face_service.py` untuk akurasi lebih tinggi (tapi lebih lambat)
- Adjust tolerance value untuk mengubah sensitivitas pengenalan

## Keamanan

⚠️ **Penting untuk Production:**
- Ubah `SECRET_KEY` di `.env`
- Set `FLASK_DEBUG=False`
- Gunakan HTTPS
- Implementasi authentication/authorization
- Validate dan sanitize input
- Implement rate limiting

## Lisensi

Project ini dibuat untuk keperluan pembelajaran dan pengembangan.

## Support

Jika ada pertanyaan atau issues, silakan buat issue di repository ini.

---

**Happy Coding! 🚀**
