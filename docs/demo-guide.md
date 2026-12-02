# LabInventory — Week 14 Demo Guide

## 1. Identitas dan target

- Nama: Aurelia Mutiah Raudyatuzzahra
- NIM: 24/534903/TK/59310
- Proyek: LabInventory — Sistem Inventaris Barang Laboratorium Berbasis Cloud
- Track C — Serverless (Lambda Function URL, Lambda, S3, IAM, CloudWatch)
- Durasi video: 3–5 menit; target 4 menit 30 detik.
- Status: draft sebelum deployment Week 14. Narasi hasil hanya boleh digunakan setelah hasil aktual diverifikasi.

## 2. Persiapan sebelum merekam

- [ ] Selesaikan deployment dan pengujian sesuai `deployment-plan.md`, `testing-plan.md`, dan `aws-testing-guide.md`.
- [ ] Pastikan sesi AWS masih aktif dan endpoint dapat diakses oleh client berizin.
- [ ] Siapkan diagram as-built yang sesuai dengan resource aktual.
- [ ] Buka tab diagram, Lambda, S3, CloudShell, CloudWatch, dan repository.
- [ ] Siapkan bukti persistence dan failure/recovery yang sudah diambil saat pengujian.
- [ ] Gunakan data sintetis; jangan tampilkan kredensial, Authorization header, session token, presigned URL, atau informasi akun yang tidak diperlukan.
- [ ] Matikan notifikasi dan uji mikrofon serta keterbacaan layar.
- [ ] Latihan sekali dan ukur durasi aktual.

## 3. Timeline dan narasi

### 00:00–00:20 — Opening

**Layar:** judul proyek dan identitas.

**Narasi:**

Halo, saya Aurelia Mutiah Raudyatuzzahra. Pada tugas Cloud Computing ini, saya mengembangkan LabInventory, yaitu aplikasi inventaris barang laboratorium berbasis cloud. Aplikasi menyediakan REST API untuk menambah, membaca, memperbarui, dan menghapus data barang.

### 00:20–00:55 — Architecture Overview

**Layar:** `architecture.png` yang sudah disesuaikan dengan implementasi aktual.

**Narasi:**

Saya memilih Track C, yaitu serverless, dengan adaptasi Lambda Function URL dan Amazon S3. Client mengirim request HTTPS yang diautentikasi menggunakan AWS IAM. Lambda menjalankan logika CRUD dan validasi data, kemudian membaca atau menyimpan inventaris dalam objek JSON di S3. Execution role memberikan izin akses layanan, sedangkan CloudWatch mencatat log eksekusi. Arsitektur ini tidak membutuhkan pengelolaan server secara langsung.

### 00:55–01:30 — AWS Console Walkthrough

**Layar:** Lambda function, runtime dan handler, Function URL, S3 bucket dan objek inventory.json.

**Narasi:**

Pada AWS Console, aplikasi dijalankan menggunakan Lambda dengan runtime Python 3.11. Function URL menjadi antarmuka HTTP aplikasi dengan autentikasi AWS IAM. Nama bucket dan object key dikonfigurasi melalui environment variable. Data inventaris disimpan secara persisten di Amazon S3, terpisah dari lingkungan eksekusi Lambda.

Sesuaikan nama resource, runtime, dan konfigurasi dengan hasil deployment aktual.

### 01:30–02:50 — Live Application Demo

**Layar:** CloudShell dengan repository dan dependency sudah siap. Tampilkan request aktual, status HTTP, ID barang, perubahan atribut, dan data tersimpan.

Gunakan helper HTTP bertanda tangan dari `aws-testing-guide.md` untuk demonstrasi bertahap. Urutan yang disarankan:

1. GET /barang — tampilkan kondisi awal (200).
2. POST /barang — buat barang sintetis (201), catat ID yang dikembalikan.
3. GET /barang — pastikan barang muncul (200).
4. PUT /barang/{id_barang} — ubah jumlah dan kondisi (200).
5. GET /barang — verifikasi perubahan (200).
6. Tampilkan objek S3 yang memuat barang sebelum dihapus.
7. DELETE /barang/{id_barang} — hapus hanya barang demo (200).
8. GET /barang — verifikasi barang demo sudah tidak ada (200).

**Narasi:**

Sekarang saya mengakses endpoint melalui CloudShell. Pertama, saya membaca data inventaris menggunakan GET. Selanjutnya saya menambahkan barang menggunakan POST. Respons 201 menunjukkan barang berhasil dibuat dengan ID unik. Data tersebut dapat dibaca kembali melalui GET. Dengan PUT, saya mengubah jumlah dan kondisi barang. Perubahan juga tersimpan pada objek JSON di S3. Terakhir, saya menghapus barang demo menggunakan DELETE dan memastikan barang tersebut sudah tidak ada melalui GET.

Narasi status sukses di atas hanya digunakan jika respons aktual sesuai. Jangan menghapus data lain atau mengosongkan bucket untuk keperluan demo.

### 02:50–03:40 — Testing and Verification

**Layar:** hasil automated tests lokal, ringkasan HTTP test, bukti persistence dan failure/recovery yang sudah direkam atau diambil sebelumnya.

**Narasi draft (sesuaikan hasil aktual):**

Pada pengujian lokal, 78 automated tests telah lulus, mencakup logika inventaris, simulasi integrasi AWS, dan script pengujian HTTP. Pengujian endpoint aktual mencakup operasi CRUD, validasi input, ID yang tidak ditemukan, serta request tanpa autentikasi. Untuk menguji persistensi, saya menyimpan barang sebelum pembaruan konfigurasi Lambda dan memeriksa kembali ID serta atribut barang setelah pembaruan. Saya juga mensimulasikan kegagalan penyimpanan melalui konfigurasi bucket yang salah, kemudian mengembalikan konfigurasi dan memeriksa pemulihan aplikasi.

Tambahkan hasil aktual: [HTTP passed/total], [hasil persistence], [status failure], [status recovery]. Klaim pergantian execution environment hanya jika didukung bukti; jika tidak, sebut pengujian persistensi setelah pembaruan konfigurasi atau redeployment saja. Jangan menjalankan simulasi kegagalan saat merekam apabila berisiko mengganggu demo live; tampilkan bukti aktual yang sudah dikumpulkan.

### 03:40–04:10 — Security and Monitoring

**Layar:** AWS_IAM, LabRole, S3 Block Public Access dan encryption, CloudWatch log aktual.

**Narasi:**

Dari sisi keamanan, Function URL menggunakan autentikasi AWS IAM dan bucket S3 tidak dibuka untuk akses publik. Penyimpanan menggunakan enkripsi SSE-S3. Lambda menggunakan LabRole yang disediakan sandbox. CloudWatch membantu memantau request, status respons, serta kesalahan aplikasi. Kredensial tidak disimpan di repository.

Verifikasi konfigurasi aktual dan audit Git sebelum menyampaikan klaim. Jangan mengklaim LabRole menerapkan least privilege penuh.

### 04:10–04:30 — Trade-offs and Closing

**Layar:** diagram dan repository.

**Narasi:**

Arsitektur serverless mempermudah deployment tanpa mengelola server. Namun, penyimpanan dalam satu objek JSON memiliki keterbatasan skalabilitas. Conditional write menggunakan ETag membantu mencegah perubahan data saling menimpa. Untuk skala lebih besar, penyimpanan berbasis database dapat dipertimbangkan. Demikian demonstrasi LabInventory. Terima kasih.

## 4. Perintah pengujian pendukung

Jalankan setelah deployment, bukan saat persiapan lokal. Ikuti prosedur clone, branch, dependency, dan autentikasi pada `aws-testing-guide.md` terlebih dahulu.

```bash
python3 scripts/api_test.py --url "https://YOUR_FUNCTION_URL.lambda-url.us-east-1.on.aws/" --region us-east-1
```

Ganti placeholder dengan URL aktual. Gunakan interpreter environment yang sudah berisi dependency. Script otomatis membuat, memperbarui, dan menghapus barang uji; gunakan helper manual untuk menunjukkan data S3 sebelum penghapusan. Jangan menganggap output PASS sebelum benar-benar dijalankan.

Pengujian lokal (PowerShell):

```powershell
python -m unittest discover -s tests -v
```

## 5. Checklist setelah merekam

- [ ] Durasi aktual 3–5 menit.
- [ ] Endpoint live dan empat operasi CRUD terlihat.
- [ ] Data tersimpan di S3 terlihat sebelum penghapusan.
- [ ] AWS Console dan diagram as-built terlihat.
- [ ] Bukti testing, persistence, recovery, security, dan monitoring sesuai hasil aktual.
- [ ] Narasi menjelaskan trade-offs dan tidak melebih-lebihkan hasil.
- [ ] Audio jelas dan teks layar terbaca.
- [ ] Tidak ada kredensial atau informasi autentikasi pada video.
- [ ] Simpan video dan periksa akses tautan bagi penilai jika menggunakan tautan.
- [ ] Bersihkan data demo dan resource sesuai deployment plan setelah seluruh bukti dan rekaman aman.

Nama video usulan: `534903_LabInventory_Week14_Demo.mp4`. Sesuaikan dengan ketentuan pengumpulan dosen apabila tersedia.

## 6. Status finalisasi

| Item | Status |
|---|---|
| Draft narasi dan alur | Prepared |
| Deployment Week 14 | Pending |
| Live HTTP testing | Pending |
| Persistence dan recovery | Pending |
| Rekaman video | Pending |
| Pemeriksaan durasi dan akses | Pending |

Panduan ini merupakan dokumen persiapan, bukan bukti bahwa deployment atau pengujian Week 14 telah selesai.
