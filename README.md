# Ringkasan untuk atasan

- Dari 297 baris, 262 kunjungan dari 121 peserta masuk laporan.
- Sebanyak 17 baris duplikat dibuang dan 18 kunjungan ditolak. Enam penolakan disebabkan waktu selesai kosong atau rusak.
- Waktu dan biaya yang rusak sengaja dibiarkan tanpa perkiraan agar angka laporan dapat ditelusuri ke sumber.
- Dengan satu hari tambahan, prioritas saya adalah mengonfirmasi kapan revisi petugas menggantikan catatan pertama, lalu menyelaraskan contoh dan tes.

## Cara menjalankan

Gunakan Python 3.11 atau lebih baru dari folder yang memuat README ini.

```powershell
py -3 laporan.py
py -3 -m unittest -v test_latihan
py -3 catatan.py
```

Bagian A menghasilkan OUTPUT.json. Bagian B menghasilkan OUTPUT_B.json dan mencetak hasil evaluasi.

## Keputusan, asumsi, dan temuan

- Duplikat memakai baris pertama sesuai aturan nomor 2 dan diperiksa sebelum validasi. Pada K-0042, laporan memakai Rp120.000. Contoh operasional memilih revisi Rp135.000.
- Durasi dibulatkan ke atas per kunjungan. Durasi 12 menit 40 detik menjadi 13 menit. Contoh operasional menyebut 12.
- Offset pada masing-masing waktu diutamakan. Jika tidak tersedia, digunakan zona pada baris CSV.
- Aturan tanggal menyebut hari setempat, sedangkan format laporan meminta WIB. Agregat harian menggunakan WIB. Pilihan ini perlu dikonfirmasi kepada pemilik data.
- T-05 dimulai pukul 09.00 UTC+8 dan selesai pukul 09.30 UTC+7. Selisihnya 90 menit. Contoh bawaan menulis 30.
- Nama layanan dicocokkan ke daftar resmi setelah normalisasi. Kode peserta diasumsikan tidak memiliki spasi yang bermakna.
- Biaya pecahan dijumlahkan dengan Decimal. Total per layanan dibulatkan satu kali ke rupiah terdekat dengan setengah ke atas.
- Waktu mulai rusak, zona yang diperlukan tetapi tidak dikenali, atau identitas kosong mendapat alasan lainnya jika tidak ada alasan yang lebih awal.
- Pemeriksaan jumlah menghasilkan 262 valid + 18 ditolak + 17 duplikat = 297 baris.

## Bagian B

Program memproses 40 catatan. Dari 20 catatan berlabel, waktu tunggu cocok 19/20, topik 20/20, dan permintaan dihubungi 20/20. Ketiga atribut cocok sekaligus pada 19/20 catatan.

Pada C-011, teks menyebut waktu dilayani 10 menit dan waktu menunggu 40 menit. Program menghasilkan 40, sedangkan label berisi 10. Label asli dipertahankan dalam evaluasi.

Aturan telah diperiksa pada label yang tersedia. Kinerja pada gaya penulisan baru masih perlu diuji menggunakan sampel terpisah.
