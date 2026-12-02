# Design Brief — LabInventory

## Identitas Mahasiswa

- Nama: Aurelia Mutiah Raudyatuzzahra
- NIM: 24/534903/TK/59310
- Kelas: Teknologi Informasi/B
- Mata Kuliah: Cloud Computing
- Judul Proyek: LabInventory — Sistem Inventaris Barang Laboratorium Berbasis Cloud
- Architecture Track: Track C — Serverless Architecture

## 1. Latar Belakang dan Tujuan

LabInventory merupakan prototipe inventaris barang laboratorium berbasis cloud untuk membantu pencatatan dan pembaruan data secara terpusat. Pendekatan serverless mengurangi kebutuhan pengelolaan server secara langsung. Sistem menyediakan empat operasi CRUD melalui REST API HTTPS terautentikasi, penyimpanan persisten, validasi data, konsistensi perubahan, dan monitoring.

## 2. Ruang Lingkup

Sistem berfokus pada pengelolaan satu entitas, yaitu Barang,
dengan empat fungsi utama:

1. Menambahkan barang baru.
2. Menampilkan seluruh data barang.
3. Memperbarui data barang berdasarkan ID.
4. Menghapus data barang berdasarkan ID.

Sistem juga menyediakan validasi data, penanganan kesalahan,
penyimpanan persisten, autentikasi AWS IAM, dan pencatatan
aktivitas aplikasi.

Frontend, autentikasi pengguna pada tingkat aplikasi,
peminjaman barang, dan pelaporan inventaris tidak termasuk
dalam ruang lingkup prototipe.

## 3. Model Data

| Atribut | Tipe Data | Keterangan |
|---|---|---|
| id_barang | String | Identitas unik yang dibuat otomatis |
| nama_barang | String | Nama barang, tidak boleh kosong |
| kategori | String | Kategori barang, tidak boleh kosong |
| jumlah | Integer | Jumlah barang, minimal 0 |
| kondisi | String | Baik, Rusak Ringan, atau Rusak Berat |

Data inventaris disimpan dalam bentuk array JSON pada
objek inventory.json di Amazon S3.

Aplikasi melakukan validasi terhadap data masukan dan
struktur data yang tersimpan, termasuk pemeriksaan ID
barang, duplikasi ID, serta validitas atribut barang.

Data yang digunakan dalam pengujian merupakan data
contoh, bukan data inventaris laboratorium aktual.

## 4. Rancangan API

| Method | Endpoint | Fungsi | Success Status |
|---|---|---|---|
| POST | /barang | Menambahkan barang | 201 Created |
| GET | /barang | Menampilkan seluruh barang | 200 OK |
| PUT | /barang/{id_barang} | Memperbarui barang | 200 OK |
| DELETE | /barang/{id_barang} | Menghapus barang | 200 OK |

Pertukaran data menggunakan format JSON. Operasi PUT
menggunakan pembaruan penuh terhadap atribut barang
dengan mempertahankan ID yang sudah ada.

### Error Handling

| Status Code | Keterangan |
|---|---|
| 400 Bad Request | Input atau request tidak valid |
| 403 Forbidden | Akses ditolak oleh mekanisme autentikasi atau izin AWS |
| 404 Not Found | Barang atau endpoint tidak ditemukan |
| 405 Method Not Allowed | HTTP method tidak didukung |
| 409 Conflict | Terjadi konflik perubahan data inventaris |
| 500 Internal Server Error | Terjadi kesalahan internal atau penyimpanan |

Status 403 berasal dari mekanisme akses AWS, sedangkan
status lainnya ditangani oleh aplikasi sesuai dengan
kondisi request dan penyimpanan.

## 5. Arsitektur Cloud

Track C — Serverless Architecture, diimplementasikan pada AWS Academy Cloud Foundations Sandbox Lingkungan Hidup, region `us-east-1`. Deployment Week 14 diverifikasi pada 2 Desember 2026.

| Layanan | Peran |
|---|---|
| Lambda Function URL | Endpoint HTTPS dengan AWS_IAM |
| AWS Lambda | Routing, validasi, dan CRUD |
| Amazon S3 | Penyimpanan persisten `inventory.json` |
| AWS IAM | Autentikasi dan izin akses |
| Amazon CloudWatch | Logging dan monitoring |
| AWS CloudShell | Client pengujian HTTP |

Client menandatangani request dengan AWS SigV4, mengakses Function URL, kemudian Lambda memproses request dan membaca atau memperbarui S3. Response dikembalikan dalam format JSON dan aktivitas dicatat pada CloudWatch.

Function URL dan S3 merupakan adaptasi Track C untuk prototipe satu entitas: lebih sederhana daripada menambahkan API Gateway dan database terpisah, tetapi memiliki keterbatasan pengelolaan API dan skalabilitas penyimpanan. Diagram aktual tersedia pada [Architecture Design](architecture.md).

## 6. Keamanan dan Konsistensi Data

S3 menggunakan Block All Public Access dan SSE-S3. Lambda menggunakan LabRole bawaan sandbox, bukan custom least-privilege policy. Function URL menggunakan AWS_IAM; kredensial tidak ditanamkan dalam source code. Komunikasi menggunakan HTTPS tanpa custom VPC.

Validasi input dan data tersimpan mencegah pemrosesan data tidak valid. Conditional writes menggunakan ETag dengan IfMatch atau IfNoneMatch untuk mengurangi lost update. Konflik menghasilkan HTTP 409; client perlu membaca ulang data sebelum mencoba kembali. Konflik telah diuji melalui simulasi lokal, bukan pengujian concurrent write langsung pada AWS.

## 7. Ringkasan Hasil Implementasi

| Pengujian | Hasil |
|---|---|
| Week 12 baseline | 35/35 lokal; 9/9 Lambda Test Event; HTTP GET 200 |
| Week 14 automated tests | 78/78 PASS |
| Deployment package validation | PASS |
| Live HTTP API dan regression | 10/10 PASS pada masing-masing dua pelaksanaan |
| Persistensi | Data tetap tersedia setelah perubahan memori Lambda 128 ke 256 MB dan execution environment baru |
| Failure/recovery | HTTP 200 → 500 (NoSuchBucket) → 200; data tetap utuh |
| Keamanan | Unsigned request 403; AWS_IAM, S3 public access blocks, SSE-S3 dan LabRole diverifikasi |
| Monitoring | CloudWatch request, response dan error logs tersedia |
| Cleanup | DELETE 200; GET akhir total 0; S3 berisi [] |

Konfigurasi Lambda dikembalikan ke 128 MB, timeout 15 detik, dan bucket asli. End Lab telah memulai terminasi resource; penyelesaian terminasi dan penghentian biaya tidak diverifikasi. Endpoint tidak diasumsikan masih aktif. Prosedur dan bukti pengujian tersedia pada [Testing Plan](testing-plan.md).

## 8. Batasan dan Asumsi

- Sistem merupakan prototipe akademik, bukan sistem produksi.
- Penyimpanan menggunakan satu objek JSON.
- Setiap perubahan memerlukan pembacaan dan penulisan
  kembali data inventaris.
- Conditional writes mengurangi risiko lost update,
  tetapi tidak menghilangkan keterbatasan skalabilitas.
- Client perlu menangani konflik HTTP 409; konflik aktual
  pada AWS belum diuji secara langsung.
- IAM mengikuti kebijakan LabRole bawaan sandbox.
- Custom least-privilege IAM policy belum diterapkan
  secara penuh.
- Belum tersedia frontend dan autentikasi pengguna aplikasi.
- Belum dilakukan load testing dan penetration testing.
- Persistensi data bergantung pada keberadaan resource S3.
- Ketersediaan infrastruktur mengikuti kebijakan dan masa
  aktif AWS Academy Sandbox.

Pengembangan berikutnya dapat mempertimbangkan penggunaan
Amazon DynamoDB, custom IAM policy berdasarkan prinsip
least privilege, antarmuka pengguna, serta pengujian
keamanan dan performa yang lebih menyeluruh.

## 9. Repository dan Dokumentasi

Source code, dokumentasi, dan riwayat pengembangan
tersedia pada:

https://github.com/aurelia-mutiah/labinventory-cloud

Dokumentasi pendukung:

- [README](../README.md)
- [Architecture Design](architecture.md)
- [As-built Architecture Diagram](architecture.png)
- [Deployment Plan](deployment-plan.md)
- [Testing Plan](testing-plan.md)
- [Evidence Documentation](../evidence/README.md)

Repository menggunakan Git untuk mencatat perkembangan
implementasi secara bertahap.

## 10. Kesimpulan

LabInventory berhasil diimplementasikan dan diverifikasi selama sesi AWS Week 14. Empat operasi CRUD, penyimpanan persisten, autentikasi AWS IAM, monitoring, dan pemulihan kesalahan telah diuji. Sistem tetap merupakan prototipe akademik dengan batasan yang dijelaskan di atas.
