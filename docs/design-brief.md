
# Design Brief — LabInventory

## Identitas Mahasiswa

- Nama: Aurelia Mutiah Raudyatuzzahra
- NIM: 24/534903/TK/59310
- Kelas: Teknologi Informasi/B
- Mata Kuliah: Cloud Computing
- Judul Proyek: LabInventory — Sistem Inventaris Barang Laboratorium Berbasis Cloud
- Architecture Track: Track C — Serverless Architecture

## 1. Gambaran Umum dan Latar Belakang

LabInventory merupakan prototipe sistem inventaris barang
laboratorium berbasis cloud yang dikembangkan untuk membantu
pengelolaan data peralatan dan barang laboratorium secara
terpusat.

Pencatatan inventaris secara manual dapat menyebabkan
ketidaksesuaian data, kesulitan memperbarui informasi barang,
dan keterbatasan akses terhadap informasi inventaris.

LabInventory memanfaatkan pendekatan serverless pada Amazon
Web Services (AWS) untuk menyediakan fungsi pengelolaan
data tanpa harus mengelola server secara langsung.

Pengembangan dilakukan secara bertahap melalui Week 12
(Design and AWS Setup) dan Week 14 (Working AWS Application
and Final Submission).

## 2. Tujuan

- Menyediakan sistem pengelolaan data inventaris laboratorium.
- Mengimplementasikan empat operasi CRUD terhadap entitas Barang.
- Menyediakan REST API melalui HTTPS terautentikasi.
- Memanfaatkan layanan cloud untuk pemrosesan dan penyimpanan data.
- Menerapkan validasi input dan data inventaris yang tersimpan.
- Mengurangi risiko konflik perubahan data secara bersamaan.
- Menerapkan konfigurasi keamanan dan monitoring aplikasi.
- Memverifikasi fungsi aplikasi, persistensi data, dan failure recovery.
- Mendokumentasikan implementasi dan hasil pengujian cloud.

## 3. Ruang Lingkup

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

## 4. Model Data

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

## 5. Rancangan API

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

## 6. Arsitektur Cloud

### 6.1 Pemilihan Architecture Track

**Track C — Serverless Architecture**

LabInventory menggunakan pendekatan serverless pada
AWS Academy Cloud Foundations Sandbox Lingkungan Hidup.

Implementasi Week 12 menggunakan region US East
(N. Virginia), us-east-1. Region yang sama menjadi
target deployment Week 14.

| Layanan | Peran |
|---|---|
| AWS Lambda | Menjalankan logika CRUD, routing, dan validasi data |
| Lambda Function URL | Menyediakan antarmuka HTTPS |
| Amazon S3 | Menyimpan data inventaris secara persisten |
| AWS IAM | Mengatur autentikasi dan izin akses layanan |
| Amazon CloudWatch | Mencatat aktivitas, kesalahan, dan informasi eksekusi |
| AWS CloudShell | Menyediakan lingkungan pengujian HTTP API |

### 6.2 Alur Arsitektur

1. Client mengirimkan request HTTPS yang ditandatangani
   menggunakan AWS Signature Version 4.
2. Lambda Function URL memproses autentikasi AWS IAM.
3. AWS Lambda menerima dan memproses request.
4. Aplikasi melakukan routing dan validasi data.
5. Lambda membaca atau memperbarui data pada Amazon S3.
6. Lambda mengembalikan response dalam format JSON.
7. Aktivitas dan hasil eksekusi dicatat pada CloudWatch.

### 6.3 Pertimbangan Pemilihan Layanan

AWS Lambda dipilih karena dapat menjalankan logika
aplikasi tanpa pengelolaan server virtual secara langsung.

Lambda Function URL dipilih karena menyediakan antarmuka
HTTPS langsung tanpa memerlukan komponen API Gateway.

Amazon S3 dipilih karena kebutuhan penyimpanan prototipe
masih sederhana dan hanya mencakup satu entitas utama.

Pemilihan Lambda Function URL dan Amazon S3 merupakan
adaptasi Track C untuk kebutuhan prototipe dan lingkungan
AWS Academy Sandbox.

Diagram dan konfigurasi arsitektur secara lengkap tersedia
pada [Architecture Design](architecture.md).

## 7. Keamanan, Jaringan, dan Konsistensi Data

### 7.1 Keamanan

Konfigurasi keamanan yang diterapkan pada Week 12 dan
menjadi target verifikasi Week 14 meliputi:

- Amazon S3 Block All Public Access.
- Default encryption menggunakan SSE-S3.
- AWS Lambda menggunakan execution role LabRole.
- Lambda Function URL menggunakan autentikasi AWS_IAM.
- Request HTTPS ditandatangani menggunakan AWS Signature Version 4.
- Kredensial AWS tidak ditanamkan dalam source code.
- File credentials dan screenshot mentah dikecualikan dari Git.

Aplikasi juga menerapkan validasi input dan memberikan
response kesalahan internal yang tidak menampilkan
detail teknis penyimpanan kepada client.

### 7.2 Jaringan

Arsitektur tidak menggunakan custom VPC, subnet,
NAT Gateway, atau Internet Gateway.

Komunikasi client dengan Function URL menggunakan HTTPS.
Akses Lambda terhadap Amazon S3 menggunakan AWS SDK
dan izin dari execution role.

AWS Lambda dan Amazon S3 direncanakan berada pada region
yang sama, yaitu us-east-1.

### 7.3 Konsistensi Data

Implementasi Week 14 menggunakan optimistic concurrency
control melalui mekanisme S3 ETag dan conditional writes.

Aplikasi membaca data inventaris beserta ETag, kemudian
menggunakan IfMatch ketika memperbarui objek yang sudah
ada atau IfNoneMatch ketika membuat objek baru.

Apabila terjadi perubahan objek oleh request lain,
conditional write dapat ditolak untuk mengurangi risiko
lost update.

Aplikasi menangani konflik tersebut dengan mengembalikan
HTTP 409 Conflict. Client perlu mengulangi request
berdasarkan kondisi data terbaru.

Mekanisme ini telah diuji melalui simulasi integrasi AWS
secara lokal dan masih memerlukan verifikasi pada
deployment AWS Week 14.

## 8. Hasil dan Rencana Pengujian

### 8.1 Week 12 — Baseline

| Pengujian | Hasil |
|---|---|
| Unit testing lokal | 20/20 PASS |
| Simulasi integrasi AWS secara lokal | 15/15 PASS |
| Total automated testing | 35/35 PASS |
| Pengujian fungsional AWS Lambda | 9/9 PASS |
| Konektivitas HTTPS melalui Function URL | HTTP 200 OK |
| Verifikasi penyimpanan Amazon S3 | PASS |
| Verifikasi Amazon CloudWatch Logs | PASS |
| Verifikasi Block Public Access dan SSE-S3 | PASS |

Seluruh operasi CRUD berhasil diuji melalui Lambda Test
Event, termasuk validasi jumlah negatif dan penanganan
barang yang tidak ditemukan.

Pengujian HTTPS aktual dilakukan melalui AWS CloudShell
menggunakan metode GET /barang dengan autentikasi AWS_IAM.

### 8.2 Week 14 — Local Verification

| Pengujian | Hasil |
|---|---|
| Inventory and storage testing | 30/30 PASS |
| Simulated AWS integration testing | 30/30 PASS |
| HTTP API script testing | 18/18 PASS |
| Total automated testing | 78/78 PASS |
| Deployment SDK regression testing | 78/78 PASS |
| Deployment ZIP integrity | PASS |
| Source code consistency | PASS |
| Isolated Lambda handler validation | PASS |

Pengujian lokal mencakup operasi CRUD, validasi input,
validasi data tersimpan, conditional writes, storage
conflicts, error handling, application logging, dan
AWS SigV4 request signing.

Pengujian integrasi lokal menggunakan mock dan
Botocore Stubber sehingga tidak menggantikan
pengujian layanan AWS aktual.

### 8.3 Week 14 — Cloud Verification

| Pengujian | Status |
|---|---|
| AWS redeployment | PENDING |
| Automated HTTP API testing — 10 scenarios | PENDING |
| Live HTTP CRUD verification | PENDING |
| Persistence after Lambda redeployment | PENDING |
| Failure and recovery verification | PENDING |
| Unauthorized HTTP request verification | PENDING |
| CloudWatch monitoring verification | PENDING |
| AWS security configuration verification | PENDING |

Pengujian persistensi direncanakan dengan membuat
data inventaris, melakukan redeployment Lambda tanpa
mengubah penyimpanan, dan membaca kembali data tersebut.

Pengujian failure and recovery direncanakan dengan
menggunakan konfigurasi penyimpanan yang tidak valid,
memeriksa response kesalahan, kemudian mengembalikan
konfigurasi yang benar.

Hasil aktual akan didokumentasikan setelah deployment
dan pengujian AWS Week 14 selesai.

## 9. Batasan dan Asumsi

- Sistem merupakan prototipe akademik, bukan sistem produksi.
- Penyimpanan menggunakan satu objek JSON.
- Setiap perubahan memerlukan pembacaan dan penulisan
  kembali data inventaris.
- Conditional writes mengurangi risiko lost update,
  tetapi tidak menghilangkan keterbatasan skalabilitas.
- Client perlu menangani konflik HTTP 409.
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

## 10. Repository dan Dokumentasi

Source code, dokumentasi, dan riwayat pengembangan
tersedia pada:

https://github.com/aurelia-mutiah/labinventory-cloud

Dokumentasi pendukung:

- [README](../README.md)
- [Architecture Design](architecture.md)
- [Deployment Plan](deployment-plan.md)
- [Testing Plan](testing-plan.md)
- [Evidence Documentation](../evidence/README.md)

Repository menggunakan Git untuk mencatat perkembangan
implementasi secara bertahap.

Selama pengembangan Week 14, perubahan dikerjakan pada
branch feature/week14-final untuk mempertahankan
baseline Week 12 pada branch main.

## 11. Status Implementasi dan Kesimpulan

| Komponen | Status |
|---|---|
| Architecture Track Selection | COMPLETED |
| Week 12 AWS Implementation | COMPLETED |
| Week 14 Local Implementation | COMPLETED |
| Week 14 Automated Testing | PASSED — 78/78 |
| Deployment Package Preparation | COMPLETED |
| Deployment Package Validation | PASSED |
| Supporting Documentation | IN PROGRESS |
| Week 14 AWS Deployment | PENDING |
| Live HTTP API Verification | PENDING |
| Persistence and Failure Recovery | PENDING |
| Final As-built Architecture | PENDING |
| Demo Video | PENDING |
| Resource Cleanup | PENDING |
| Final Submission | PENDING |

**Overall Week 14 Status: IN PROGRESS**

LabInventory dikembangkan sebagai prototipe sistem
inventaris barang laboratorium berbasis cloud menggunakan
Track C — Serverless Architecture.

Implementasi Week 12 telah membuktikan integrasi AWS
Lambda dengan Amazon S3, operasi CRUD, konektivitas
HTTPS terautentikasi, dan monitoring melalui CloudWatch.

Pengembangan Week 14 meningkatkan reliability aplikasi
melalui validasi data tersimpan, conditional writes,
penanganan storage conflict, application logging, dan
automated HTTP API testing.

Seluruh 78 pengujian otomatis lokal berhasil dan
deployment package telah melewati validasi.

Status akhir implementasi akan ditentukan berdasarkan
deployment, pengujian AWS aktual, dan bukti demonstrasi
Week 14.
