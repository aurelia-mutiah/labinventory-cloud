# LabInventory

**Sistem Inventaris Barang Laboratorium Berbasis Cloud**

Prototipe backend pengelolaan inventaris barang laboratorium
menggunakan Track C — Serverless Architecture pada Amazon Web
Services (AWS).

![Python](https://img.shields.io/badge/Python-3.11-blue)
![AWS](https://img.shields.io/badge/AWS-Serverless-orange)
![Track](https://img.shields.io/badge/Track-C-purple)
![Automated Tests](https://img.shields.io/badge/Automated%20Tests-78%2F78%20Passed-brightgreen)
![Deployment Package](https://img.shields.io/badge/Deployment%20Package-Validated-brightgreen)
![Live HTTP Tests](https://img.shields.io/badge/Live%20HTTP%20Tests-10%2F10%20Passed-brightgreen)
![AWS Session](https://img.shields.io/badge/AWS%20Session-Ended-lightgrey)

## Identitas Pengembang

| Informasi | Keterangan |
|---|---|
| Nama | Aurelia Mutiah Raudyatuzzahra |
| NIM | 24/534903/TK/59310 |
| Mata Kuliah | Cloud Computing |
| Kelas | Teknologi Informasi/B |
| Architecture Track | Track C — Serverless |

## Demo Video

Video demonstrasi LabInventory mencakup penjelasan desain arsitektur dan alasan pemilihan layanan AWS, implementasi aplikasi, pengujian REST API dan operasi CRUD, persistensi data, keamanan, serta skenario kegagalan dan pemulihan sistem.

**[Watch LabInventory Demo Video (Google Drive)](https://drive.google.com/file/d/1W5pzkSzBUHCS5MsN6tMINDA2z8POeqUX/view?usp=sharing)**

## 1. Project Overview

LabInventory adalah prototipe backend inventaris laboratorium dengan empat operasi CRUD melalui REST API HTTPS. Implementasi menggunakan Track C — Serverless pada AWS Academy Cloud Foundations Sandbox Lingkungan Hidup. Lambda menjalankan logika aplikasi, S3 menyimpan data JSON, dan CloudWatch mencatat aktivitas aplikasi.

Implementasi dan pengujian AWS Week 14 dilakukan pada 2 Desember 2026. Sesi sandbox telah diakhiri; endpoint tidak dijamin tersedia setelah End Lab.

## 2. Cloud Architecture

![LabInventory AWS Architecture](docs/architecture.png)

Diagram as-built Week 14. [Diagram editable](docs/architecture.drawio) | [Detail arsitektur](docs/architecture.md).

| Service | Purpose |
|---|---|
| AWS Lambda | Menjalankan logika aplikasi dan operasi CRUD |
| Lambda Function URL | Menyediakan antarmuka HTTPS |
| Amazon S3 | Menyimpan data inventaris secara persisten |
| AWS IAM | Mengatur autentikasi dan izin akses |
| Amazon CloudWatch | Mencatat aktivitas dan kesalahan aplikasi |
| AWS CloudShell | Lingkungan pengujian HTTP API |

Client mengirim HTTPS request dengan AWS SigV4 melalui Function URL (AWS_IAM). Lambda memvalidasi request, membaca atau memperbarui objek S3 menggunakan conditional writes, mengembalikan JSON, dan mencatat log ke CloudWatch. LabRole memberikan izin eksekusi. Tidak digunakan custom VPC atau EC2. Function URL dan S3 merupakan adaptasi Track C untuk prototipe.

## 3. Application Features and Data Model

- CRUD barang, ID otomatis, validasi input dan data tersimpan.
- Adapter JSON lokal dan Amazon S3; HTTP event format v1/v2.
- Conditional writes berbasis ETag, penanganan konflik dan logging.

| Attribute | Data Type | Description |
|---|---|---|
| id_barang | String | Identitas unik yang dibuat otomatis |
| nama_barang | String | Nama barang, tidak boleh kosong |
| kategori | String | Kategori barang, tidak boleh kosong |
| jumlah | Integer | Jumlah barang, minimal 0 |
| kondisi | String | Kondisi barang berdasarkan nilai yang diizinkan |

Nilai kondisi yang diperbolehkan:

- Baik
- Rusak Ringan
- Rusak Berat

Contoh data inventaris:

```json
{
    "id_barang": "BRG-DAC9867BF6AC",
    "nama_barang": "Arduino Uno",
    "kategori": "Mikrokontroler",
    "jumlah": 15,
    "kondisi": "Baik"
}
```

ID barang dibuat secara otomatis oleh aplikasi.

Data inventaris disimpan sebagai array JSON pada objek
inventory.json di Amazon S3.

Seluruh data yang digunakan selama pengujian merupakan
data contoh, bukan data inventaris laboratorium aktual.

## 4. API Documentation

### 4.1 API Endpoints

| Method | Endpoint | Description | Success Code |
|---|---|---|---|
| POST | /barang | Menambahkan barang | 201 |
| GET | /barang | Menampilkan seluruh barang | 200 |
| PUT | /barang/{id_barang} | Memperbarui barang | 200 |
| DELETE | /barang/{id_barang} | Menghapus barang | 200 |

Pertukaran data menggunakan format JSON.

Seluruh request HTTP menuju Function URL memerlukan
autentikasi AWS IAM yang sesuai.

### 4.2 Create Barang

**POST /barang**

Request body:

```json
{
    "nama_barang": "Arduino Uno",
    "kategori": "Mikrokontroler",
    "jumlah": 15,
    "kondisi": "Baik"
}
```

Expected status: 201 Created.

ID barang dihasilkan secara otomatis oleh aplikasi.

### 4.3 Read Barang

**GET /barang**

Expected status: 200 OK.

Contoh response ketika inventaris kosong:

```json
{
    "message": "Data inventaris berhasil dibaca.",
    "total": 0,
    "data": []
}
```

### 4.4 Update Barang

**PUT /barang/{id_barang}**

Request body:

```json
{
    "nama_barang": "Arduino Uno",
    "kategori": "Mikrokontroler",
    "jumlah": 12,
    "kondisi": "Rusak Ringan"
}
```

Expected status: 200 OK.

Operasi PUT memperbarui seluruh atribut barang dengan
mempertahankan ID yang sudah ada.

### 4.5 Delete Barang

**DELETE /barang/{id_barang}**

Expected status: 200 OK.

Barang dihapus berdasarkan ID yang diberikan.

### 4.6 HTTP Status Codes

| Status Code | Description |
|---|---|
| 200 | Request berhasil |
| 201 | Barang berhasil dibuat |
| 400 | Invalid request atau validation error |
| 403 | Request ditolak oleh mekanisme autentikasi atau izin AWS |
| 404 | Barang atau endpoint tidak ditemukan |
| 405 | HTTP method tidak didukung |
| 409 | Konflik perubahan data inventaris |
| 500 | Internal server atau storage error |

HTTP 403 berasal dari mekanisme akses AWS dan bukan
response yang dihasilkan langsung oleh logika CRUD.

Ketika terjadi HTTP 409, client perlu mengulangi request
berdasarkan kondisi data terbaru.

## 5. Repository Structure

```text
labinventory-cloud/
├── docs/
│   ├── architecture.drawio
│   ├── architecture.md
│   ├── architecture.png
│   ├── deployment-plan.md
│   ├── design-brief.md
│   └── testing-plan.md
├── evidence/
│   └── README.md
├── scripts/
│   └── api_test.py
├── src/
│   ├── __init__.py
│   ├── inventory.py
│   ├── lambda_function.py
│   ├── s3_storage.py
│   └── storage.py
├── tests/
│   ├── __init__.py
│   ├── sample_data.json
│   ├── test_api_script.py
│   ├── test_aws_integration.py
│   └── test_inventory.py
├── .gitignore
├── README.md
└── requirements.txt
```

### Source Code Description

| File | Description |
|---|---|
| src/inventory.py | Logika bisnis, validasi, dan operasi CRUD |
| src/storage.py | JSON storage adapter dan storage exceptions |
| src/s3_storage.py | Amazon S3 adapter dan conditional writes |
| src/lambda_function.py | Routing request, response, logging, dan error handling |
| scripts/api_test.py | Automated HTTP API testing dengan AWS SigV4 |
| tests/test_inventory.py | Pengujian logika inventaris dan penyimpanan |
| tests/test_aws_integration.py | Simulasi integrasi AWS dan Lambda handler |
| tests/test_api_script.py | Pengujian script HTTP API |
| tests/sample_data.json | Contoh data inventaris |
| requirements.txt | Daftar dependency Python |

Virtual environment, data lokal, deployment package,
Python cache, credentials, dan screenshot mentah
dikecualikan melalui .gitignore.

## 6. Local Setup

Prasyarat: Python 3.11 dan Git. Jalankan pada Windows PowerShell:

```powershell
git clone https://github.com/aurelia-mutiah/labinventory-cloud.git
cd labinventory-cloud
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
python -m unittest discover -s tests -v
```

Dependency utama: `boto3==1.44.11`. Pengujian lokal tidak membutuhkan kredensial AWS.

## 7. AWS Deployment and Cleanup

### 7.1 Deployed Configuration (Week 14)

| Parameter | Deployed Configuration |
|---|---|
| Environment | AWS Academy Cloud Foundations Sandbox Lingkungan Hidup |
| Region | us-east-1 |
| Lambda Function | labinventory-crud |
| Runtime | Python 3.11 |
| Architecture | x86_64 |
| Memory | 128 MB |
| Timeout | 15 seconds |
| Handler | src.lambda_function.lambda_handler |
| Execution Role | LabRole |
| S3 Bucket | labinventory-534903-20261125 |
| S3 Object | inventory.json |
| HTTP Interface | Lambda Function URL |
| HTTP Authentication | AWS_IAM |
| Invoke Mode | BUFFERED |
| Monitoring | Amazon CloudWatch |

Konfigurasi digunakan pada sesi AWS tanggal 2 Desember 2026. Memory, timeout, runtime, handler, role, Function URL dan environment variables diperiksa selama pengujian; konfigurasi akhir kembali ke 128 MB dan timeout 15 detik.

### 7.2 Environment Variables

| Variable | Deployed Value |
|---|---|
| BUCKET_NAME | labinventory-534903-20261125 |
| OBJECT_KEY | inventory.json |

Untuk deployment baru, BUCKET_NAME harus disesuaikan dengan bucket yang tersedia dan dapat diakses oleh execution role.

### 7.3 Deployment

1. Aktifkan sandbox dan pilih region us-east-1.
2. Buat bucket S3 privat dengan SSE-S3 dan objek `inventory.json` berisi `[]` jika belum ada. Jangan menimpa data yang sudah ada.
3. Build ZIP berisi `src/` dan dependency Python 3.11 x86_64 sesuai [Deployment Plan](docs/deployment-plan.md).
4. Buat atau perbarui Lambda, unggah ZIP, atur handler, runtime, role dan environment variables sesuai tabel.
5. Uji Lambda dan akses S3, kemudian aktifkan Function URL dengan AWS_IAM.
6. Jalankan pengujian HTTP dari client berizin dan periksa CloudWatch.

### 7.4 Cleanup

**Cleanup aktual — 2 Desember 2026**

- Konfigurasi Lambda dipulihkan ke memory 128 MB, timeout 15 detik, bucket asli dan `inventory.json`.
- Data uji Digital Oscilloscope dihapus melalui DELETE API (HTTP 200).
- Objek S3 diperiksa kembali dan berisi `[]`.
- GET akhir menghasilkan HTTP 200, total 0, data `[]` dan Final Verification: PASS.
- End Lab dijalankan. Pesan sandbox menunjukkan resource sedang diterminasi.

Penghapusan permanen seluruh resource dan penghentian seluruh biaya belum diverifikasi secara independen. Tidak ada klaim bahwa endpoint tetap aktif setelah End Lab. Bukti cleanup: `w14_before_cleanup.png`, `w14_cleanup_test_record.png`, `w14_final_empty_inventory.png`, `w14_final_api_verification.png`, `w14_final_configuration_verification.png`, `w14_end_lab.png`.

**Cleanup deployment berikutnya**

Setelah bukti dan demonstrasi selesai, bersihkan data uji melalui API, verifikasi penyimpanan, lalu hentikan sesi sesuai kebijakan sandbox. Jika diperlukan dan diizinkan, hapus Function URL, Lambda, objek dan bucket S3 milik proyek, serta log group yang tidak lagi diperlukan. Jangan menghapus resource bawaan lab atau resource yang masih diperlukan untuk penilaian. Verifikasi terminasi jika tersedia.

Penggunaan serverless tidak berarti biaya selalu nol. Panduan deployment dan cleanup tersedia pada [Deployment Plan](docs/deployment-plan.md).

## 8. Testing and Verification

| Test Suite | Total | Passed | Failed |
|---|---:|---:|---:|
| Inventory and Storage | 30 | 30 | 0 |
| Simulated AWS Integration | 30 | 30 | 0 |
| HTTP API Script | 18 | 18 | 0 |
| Total | 78 | 78 | 0 |

Regression testing dengan dependency deployment juga lulus 78/78. Simulasi AWS lokal menggunakan mock dan Botocore Stubber, bukan layanan AWS aktual.

### 8.1 Week 14 HTTP API Testing

Script pengujian tersedia pada scripts/api_test.py.

Script menggunakan AWS Signature Version 4 dan
credential provider chain dari AWS SDK.

Jalankan dari AWS CloudShell atau lingkungan dengan
AWS session credentials yang valid.

```bash
python3 scripts/api_test.py \
  --url "https://YOUR_FUNCTION_URL.lambda-url.us-east-1.on.aws/" \
  --region us-east-1
```

Ganti placeholder dengan Function URL aktual.

| No. | Test Scenario | Expected / Actual Status | Result |
|---|---|---:|---|
| 1 | Initial inventory read | 200 / 200 | PASS |
| 2 | Create barang | 201 / 201 | PASS |
| 3 | Verify created barang | 200 / 200 | PASS |
| 4 | Update barang | 200 / 200 | PASS |
| 5 | Verify updated barang | 200 / 200 | PASS |
| 6 | Invalid quantity | 400 / 400 | PASS |
| 7 | Delete nonexistent barang | 404 / 404 | PASS |
| 8 | Delete test barang | 200 / 200 | PASS |
| 9 | Verify deletion | 200 / 200 | PASS |
| 10 | Unsigned request | 403 / 403 | PASS |

Script telah melewati pengujian lokal menggunakan mock.

**Actual Week 14 HTTP Testing Status: PASS — 10/10.**

Pengujian live melalui CloudShell dan regression test setelah recovery masing-masing menghasilkan 10 passed, 0 failed, 0 not executed. Bukti: `w14_24_http_api_test_summary.png` dan `w14_44_final_http_regression.png`.

### 8.2 Persistence Verification

**Result: PASS.** Pengujian aktual dilakukan dengan membuat data Digital Oscilloscope melalui HTTP API, memeriksa objek S3, mengubah memory Lambda dari 128 MB menjadi 256 MB, lalu membaca kembali data.

| Verification | Actual Result |
|---|---|
| ID barang | BRG-FE9FE2EFC83E |
| Nama / kategori | Digital Oscilloscope / Peralatan Elektronika |
| Jumlah / kondisi | 5 / Baik |
| GET sebelum dan sesudah perubahan | HTTP 200 |
| Lingkungan eksekusi baru | Log stream berbeda, INIT_START dan Init Duration 101.18 ms |
| Konfigurasi akhir | Memory kembali 128 MB |

ID dan atribut tetap sama setelah inisialisasi lingkungan eksekusi baru. Pengujian ini bukan pengujian persistensi setelah penghapusan sandbox. Data uji dipertahankan untuk pengujian recovery, lalu dibersihkan sebelum End Lab.

Bukti: `w14_25` sampai `w14_31` pada indeks evidence.

### 8.3 Failure and Recovery

**Result: PASS.** Kegagalan penyimpanan disimulasikan dengan mengubah BUCKET_NAME sementara menjadi `labinventory-534903-failure-test-invalid` tanpa menghapus objek asli.

| Stage | Actual Result |
|---|---|
| Normal | HTTP 200 |
| Invalid bucket | HTTP 500 — Terjadi kesalahan penyimpanan. |
| Error logging | NoSuchBucket, StorageError, HTTP 500 tercatat |
| Recovery | BUCKET_NAME dikembalikan ke bucket asli; HTTP 200 |
| Data verification | ID dan seluruh atribut barang tetap sama pada API dan S3 |
| Regression | 10/10 HTTP tests PASS |

Pemulihan dilakukan secara manual melalui konfigurasi Lambda, bukan mekanisme failover otomatis. Bukti: `w14_32` sampai `w14_37` dan `w14_44`.

### 8.4 Monitoring Verification

CloudWatch log group yang diverifikasi:

```text
/aws/lambda/labinventory-crud
```

Aplikasi mencatat:

- HTTP method dan request path.
- HTTP response status.
- Storage errors.
- Storage conflicts.
- Informasi eksekusi Lambda.
- START, END, dan REPORT.

**Actual Week 14 Monitoring Status: PASS.** Log group tersedia dan log request, HTTP 200, HTTP 500 serta pemulihan berhasil diperiksa. Log konflik penyimpanan diuji secara lokal; konflik live tidak sengaja dipicu. Bukti: `w14_30`, `w14_35`, `w14_42`, `w14_43`.

## 9. Security, Limitations and Trade-offs

### 9.1 Security Considerations

| Security Aspect | Implementation |
|---|---|
| S3 Public Access | Block All Public Access |
| S3 Encryption | SSE-S3 |
| Lambda Execution Role | LabRole |
| HTTP Authentication | AWS_IAM |
| Request Signing | AWS Signature Version 4 |
| Data in Transit | HTTPS |
| Input Validation | Application-level validation |
| Error Handling | Generic internal error response |
| Credentials | Tidak ditanamkan pada source code |
| Raw Evidence | Dikecualikan melalui .gitignore |

Pada Week 14, empat pengaturan S3 Block Public Access bernilai true, enkripsi default AES256 (SSE-S3), Function URL menggunakan AWS_IAM dan unsigned GET menghasilkan HTTP 403. LabRole dan CloudWatch juga diverifikasi. Bukti: `w14_12`, `w14_13`, `w14_24`, `w14_38` sampai `w14_43`. Pemeriksaan pola credentials pada repository dilakukan selama persiapan; audit akhir repository tetap diperlukan.

Execution role menggunakan role yang tersedia pada
AWS Academy Sandbox. Custom least-privilege policy
belum diterapkan secara penuh.

Credentials, access key, secret key, session token,
dan private key tidak boleh disimpan pada repository.

### 9.2 Storage Consistency

Penyimpanan inventaris menggunakan satu objek JSON.

Implementasi Week 14 menerapkan optimistic concurrency
control untuk mengurangi risiko lost update.

Mekanisme yang digunakan:

1. Membaca objek inventaris beserta ETag.
2. Melakukan perubahan terhadap data yang dibaca.
3. Menulis kembali menggunakan IfMatch.
4. Menggunakan IfNoneMatch untuk pembuatan objek baru.
5. Menolak perubahan apabila terjadi konflik versi.
6. Mengembalikan HTTP 409 kepada client.

Client perlu mengulangi request apabila terjadi
storage conflict.

Mekanisme conditional writes diuji melalui simulated AWS integration tests. Operasi CRUD dengan adapter S3 Week 14 berhasil pada AWS aktual. Skenario konflik simultan dan respons HTTP 409 belum diuji secara live.

Prototipe ini belum memiliki frontend, autentikasi pengguna tingkat aplikasi, load testing atau penetration testing. Penyimpanan satu objek JSON membutuhkan pembacaan dan penulisan ulang seluruh inventaris. Untuk skala lebih besar, DynamoDB dan IAM least privilege dapat dipertimbangkan. Ketersediaan resource bergantung pada sandbox.

## 10. Project Documentation

| Document | Description |
|---|---|
| [Design Brief](docs/design-brief.md) | Gambaran umum, tujuan, dan ruang lingkup |
| [Architecture Design](docs/architecture.md) | Diagram dan konfigurasi arsitektur |
| [AWS Architecture Diagram](docs/architecture.png) | Diagram arsitektur dalam format PNG |
| [Editable Architecture Diagram](docs/architecture.drawio) | Diagram yang dapat diedit melalui draw.io |
| [Deployment Plan](docs/deployment-plan.md) | Package build, deployment, recovery, dan cleanup |
| [Testing Plan](docs/testing-plan.md) | Skenario dan hasil pengujian |
| [Evidence Documentation](evidence/README.md) | Indeks bukti pengembangan dan implementasi |

Indeks evidence mencatat 32 bukti Week 12 dan 50 bukti Week 14 (82 total). Screenshot mentah tidak dimasukkan ke Git; bukti pengujian disediakan terpisah dalam paket evidence.
