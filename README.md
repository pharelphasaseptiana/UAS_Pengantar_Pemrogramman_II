# Sistem Informasi Reservasi Alat Multimedia Kampus

Proyek akhir mata kuliah **Pengantar Pemrograman** (Semester 2B).
Dibangun menggunakan Python, Flask, Supabase PostgreSQL, dan Bootstrap 5.

## 👥 Profil Mahasiswa

- **Nama**: Pharel Phasa Septiana
- **NIM**: 301250016
- **Kelas**: Semester 2B
- **Program Studi**: Teknik Informatika
- **Fakultas**: Fakultas Teknologi Informasi
- **Universitas**: Universitas Bale Bandung
- **Dosen Pengampu**: Mohammad Bayu Anggara, M.Kom
- **Tahun Akademik**: 2026

## 🚀 Fitur Utama

- **Otentikasi**: Login dan registrasi (Guest, Mahasiswa/Dosen, Admin)
- **Reservasi**: Pengajuan, status tracking, riwayat
- **Manajemen Inventaris**: CRUD Peralatan dan Kategori, update stok otomatis
- **Dashboard Admin**: Statistik lengkap, grafik (Chart.js), laporan kondisi alat
- **UI Modern**: Tema monokrom elegan, responsif, flash messages, konfirmasi modal

## 🛠️ Instalasi & Menjalankan (Local)

1. Clone repository ini.
2. Buat virtual environment (opsional namun disarankan):
   ```bash
   python -m venv venv
   source venv/bin/activate  # Mac/Linux
   venv\Scripts\activate     # Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Buat file `.env` dan konfigurasikan koneksi Supabase Anda:
   ```env
   DATABASE_URL=postgresql://[user]:[password]@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres
   SECRET_KEY=kunci-rahasia-anda
   ```
5. Inisialisasi database dan seed data kategori:
   ```bash
   flask init-db
   ```
6. Buat akun admin default:
   ```bash
   flask create-admin
   ```
   *(Login admin default: admin@unibale.ac.id / admin123)*
7. Jalankan aplikasi:
   ```bash
   python run.py
   ```
8. Akses `http://127.0.0.1:5000` di browser.

## 🌐 Deployment (Vercel)

Proyek ini telah dikonfigurasi untuk di-deploy ke Vercel:
1. Hubungkan repository GitHub ke Vercel.
2. Tambahkan Environment Variables (`DATABASE_URL` dan `SECRET_KEY`) di dashboard Vercel.
3. Deploy! Konfigurasi sudah tersedia di `vercel.json`.

## 📜 Lisensi
Dikembangkan untuk keperluan akademik Universitas Bale Bandung.
