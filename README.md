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
![Week 14](https://img.shields.io/badge/Week%2014-In%20Progress-yellow)

## Identitas Pengembang

| Informasi | Keterangan |
|---|---|
| Nama | Aurelia Mutiah Raudyatuzzahra |
| NIM | 24/534903/TK/59310 |
| Mata Kuliah | Cloud Computing |
| Kelas | Teknologi Informasi/B |
| Architecture Track | Track C — Serverless |

## 1. Project Overview

LabInventory merupakan prototipe sistem inventaris barang
laboratorium berbasis cloud yang dikembangkan untuk memenuhi
tugas mata kuliah Cloud Computing.

Sistem menyediakan pengelolaan data inventaris secara terpusat
melalui operasi Create, Read, Update, dan Delete (CRUD).

Logika aplikasi dijalankan menggunakan AWS Lambda, sedangkan
data inventaris disimpan secara persisten dalam format JSON
pada Amazon S3.

Akses HTTPS disediakan melalui Lambda Function URL dengan
autentikasi AWS IAM. Aktivitas dan kesalahan aplikasi dicatat
menggunakan Amazon CloudWatch.

Implementasi menggunakan AWS Academy Cloud Foundations
Sandbox Lingkungan Hidup.

Project ini dikembangkan dalam dua tahap:

- Week 12: Design and AWS Setup.
- Week 14: Working AWS Application and Final Submission.

## 2. Background and Objectives

Pengelolaan inventaris laboratorium secara manual dapat
menyebabkan kesulitan dalam pencatatan, pembaruan, dan
pemantauan jumlah serta kondisi barang.

LabInventory dikembangkan untuk menyediakan backend
pengelolaan inventaris yang sederhana dan terpusat dengan
memanfaatkan layanan cloud.

Tujuan pengembangan meliputi:

- Mengimplementasikan empat operasi CRUD.
- Menerapkan validasi data inventaris.
- Mengintegrasikan AWS Lambda dengan Amazon S3.
- Menyediakan REST API melalui HTTPS.
- Menerapkan autentikasi dan konfigurasi keamanan dasar.
- Menjaga konsistensi data ketika terjadi concurrent writes.
- Memverifikasi persistensi data dan pemulihan aplikasi.
- Menerapkan automated testing dan application monitoring.
- Mendokumentasikan arsitektur dan implementasi cloud.

Pendekatan serverless dipilih agar pengembangan dapat
berfokus pada fungsi aplikasi tanpa harus mengelola
server virtual secara langsung.

## 3. Application Features

### Core Features

- Menambahkan barang baru.
- Menampilkan seluruh data inventaris.
- Memperbarui informasi barang berdasarkan ID.
- Menghapus barang berdasarkan ID.
- Pembuatan ID barang secara otomatis.
- Validasi atribut barang.
- Penanganan kesalahan aplikasi.

### Technical Features

- Local JSON storage adapter.
- Amazon S3 storage adapter.
- AWS Lambda handler.
- Dukungan HTTP event format versi 1 dan versi 2.
- Lambda Function URL dengan AWS_IAM authentication.
- AWS Signature Version 4 request signing.
- Application logging melalui Amazon CloudWatch.
- Validasi struktur data yang tersimpan.
- Optimistic concurrency control menggunakan S3 ETag.
- Conditional writes menggunakan IfMatch dan IfNoneMatch.
- Penanganan storage conflict melalui HTTP 409.
- Automated testing menggunakan unittest.
- Simulasi integrasi AWS menggunakan Botocore Stubber.
- Automated HTTP API testing script.

## 4. Data Model

Sistem menggunakan satu entitas utama, yaitu Barang.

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

## 5. API Documentation

### 5.1 API Endpoints

| Method | Endpoint | Description | Success Code |
|---|---|---|---|
| POST | /barang | Menambahkan barang | 201 |
| GET | /barang | Menampilkan seluruh barang | 200 |
| PUT | /barang/{id_barang} | Memperbarui barang | 200 |
| DELETE | /barang/{id_barang} | Menghapus barang | 200 |

Pertukaran data menggunakan format JSON.

Seluruh request HTTP menuju Function URL memerlukan
autentikasi AWS IAM yang sesuai.

### 5.2 Create Barang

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

### 5.3 Read Barang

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

### 5.4 Update Barang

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

### 5.5 Delete Barang

**DELETE /barang/{id_barang}**

Expected status: 200 OK.

Barang dihapus berdasarkan ID yang diberikan.

### 5.6 HTTP Status Codes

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

## 6. Cloud Architecture

### 6.1 Architecture Track

**Track C — Serverless Architecture**

Implementasi menggunakan AWS Lambda, Lambda Function URL,
Amazon S3, AWS IAM, dan Amazon CloudWatch.

Lambda Function URL dan Amazon S3 digunakan sebagai
adaptasi arsitektur serverless untuk kebutuhan prototipe
dan lingkungan AWS Academy Sandbox.

### 6.2 Architecture Diagram

#### AWS Architecture Diagram

![LabInventory AWS Architecture](docs/architecture.png)

**Architecture Track:** Track C — Serverless Architecture

**Status:** Week 14 Target Architecture

Diagram menunjukkan target arsitektur Week 14 berdasarkan
implementasi Week 12 dan peningkatan aplikasi terbaru.
Konfigurasi aktual akan diverifikasi setelah deployment.

[Editable Architecture Diagram (.drawio)](docs/architecture.drawio)

#### Architecture Flow (Mermaid)

Diagram berikut menjelaskan alur komunikasi dan data
pada target implementasi Week 14.

```mermaid
flowchart TD
    Client["Authorized Client / AWS CloudShell"]
    Tester["AWS Lambda Console Tester"]

    subgraph AWS["AWS Cloud - us-east-1"]
        URL["Lambda Function URL - AWS_IAM"]
        Lambda["AWS Lambda - Python CRUD Handler"]
        S3["Amazon S3 - Private Bucket - inventory.json"]
        IAM["AWS IAM - LabRole"]
        CW["Amazon CloudWatch - Application Logs"]

        URL <-->|Request and Response| Lambda
        Lambda <-->|GetObject and Conditional PutObject| S3
        IAM -.->|Execution Permissions| Lambda
        Lambda -->|Request, Response and Error Logs| CW
    end

    Client <-->|HTTPS - SigV4| URL
    Tester -->|Direct Test Invocation| Lambda

    style Lambda fill:#FF9900,color:#ffffff
    style S3 fill:#569A31,color:#ffffff
    style IAM fill:#DD344C,color:#ffffff
    style CW fill:#C925D1,color:#ffffff
    style URL fill:#7055B5,color:#ffffff
```

Diagram as-built final akan disesuaikan berdasarkan
resource yang berhasil diverifikasi pada Week 14.

### 6.3 AWS Services

| Service | Purpose |
|---|---|
| AWS Lambda | Menjalankan logika aplikasi dan operasi CRUD |
| Lambda Function URL | Menyediakan antarmuka HTTPS |
| Amazon S3 | Menyimpan data inventaris secara persisten |
| AWS IAM | Mengatur autentikasi dan izin akses |
| Amazon CloudWatch | Mencatat aktivitas dan kesalahan aplikasi |
| AWS CloudShell | Lingkungan pengujian HTTP API |

### 6.4 Request and Data Flow

1. Client mengirim HTTPS request yang ditandatangani
   menggunakan AWS Signature Version 4.
2. Function URL memproses autentikasi AWS IAM.
3. Request diteruskan kepada AWS Lambda.
4. Lambda memeriksa HTTP method dan endpoint.
5. Lambda melakukan validasi input apabila diperlukan.
6. Lambda membaca data inventaris dan ETag dari Amazon S3.
7. Untuk operasi perubahan data, Lambda melakukan
   conditional write terhadap objek inventaris.
8. Lambda mengembalikan response dalam format JSON.
9. Informasi request, response, dan error dicatat melalui
   Amazon CloudWatch.

Pengujian melalui Lambda Console menggunakan direct
invocation sehingga tidak melewati Function URL.

### 6.5 Network Design

Arsitektur menggunakan layanan AWS terkelola tanpa
merancang custom VPC, subnet, atau EC2 instance.

Komunikasi client menggunakan HTTPS dan AWS IAM.
Akses Lambda terhadap Amazon S3 menggunakan AWS SDK
dan izin dari execution role.

Bucket Amazon S3 tidak dikonfigurasi sebagai
penyimpanan publik.

## 7. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Bahasa pemrograman |
| boto3 | AWS SDK for Python |
| Botocore | AWS request signing dan SDK support |
| JSON | Format pertukaran dan penyimpanan data |
| unittest | Automated testing |
| unittest.mock | Simulasi komponen aplikasi |
| Botocore Stubber | Simulasi interaksi AWS SDK |
| AWS Lambda | Serverless compute |
| Amazon S3 | Cloud object storage |
| AWS IAM | Authentication and access control |
| Amazon CloudWatch | Application monitoring |
| Git and GitHub | Version control |
| Visual Studio Code | Development environment |
| Mermaid | Architecture documentation |

## 8. Repository Structure

```text
labinventory-cloud/
├── docs/
│   ├── architecture.drawio
│   ├── architecture.md
│   ├── architecture.png
│   ├── aws-testing-guide.md
│   ├── demo-guide.md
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

## 9. Local Setup

### 9.1 Prerequisites

- Python 3.11.
- Git.
- Terminal atau PowerShell.
- Visual Studio Code atau text editor lainnya.

### 9.2 Clone Repository

```bash
git clone https://github.com/aurelia-mutiah/labinventory-cloud.git
cd labinventory-cloud
```

Selama pengembangan Week 14, implementasi terbaru
tersedia pada branch feature/week14-final.

```bash
git switch feature/week14-final
```

### 9.3 Create Virtual Environment

```powershell
python -m venv .venv
```

Aktivasi pada Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 9.4 Install Dependencies

```bash
python -m pip install -r requirements.txt
python -m pip check
```

Dependency utama:

```text
boto3==1.44.11
```

Pengujian lokal tidak memerlukan credentials AWS
atau resource cloud aktual.

## 10. Automated Testing

### 10.1 Run All Tests

```bash
python -m unittest discover -s tests -v
```

### 10.2 Run Individual Test Suites

Inventory and storage tests:

```bash
python -m unittest tests.test_inventory -v
```

Simulated AWS integration tests:

```bash
python -m unittest tests.test_aws_integration -v
```

HTTP API script tests:

```bash
python -m unittest tests.test_api_script -v
```

### 10.3 Local Testing Results

| Test Suite | Total | Passed | Failed |
|---|---:|---:|---:|
| Inventory and Storage | 30 | 30 | 0 |
| Simulated AWS Integration | 30 | 30 | 0 |
| HTTP API Script | 18 | 18 | 0 |
| Total | 78 | 78 | 0 |

**Local Automated Testing Status: PASSED**

Pengujian mencakup:

- Operasi CRUD.
- Validasi input.
- Validasi data tersimpan.
- Penanganan data rusak.
- Simulasi integrasi Amazon S3.
- Lambda request routing.
- HTTP response handling.
- Conditional writes dan storage conflicts.
- Recovery setelah konflik penyimpanan.
- Application logging.
- AWS SigV4 request signing.
- HTTP API testing workflow.

Pengujian AWS lokal menggunakan mock dan Botocore
Stubber. Hasil tersebut tidak menggantikan pengujian
pada layanan AWS aktual.

Regression testing menggunakan dependency dari
deployment package juga menghasilkan 78/78 tests passed.

## 11. AWS Deployment

### 11.1 Target Deployment Configuration

| Parameter | Target Configuration |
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

Konfigurasi mengacu pada implementasi Week 12.
Resource dan konfigurasi aktual perlu diverifikasi
kembali pada sesi AWS Week 14.

### 11.2 Environment Variables

| Variable | Target Value |
|---|---|
| BUCKET_NAME | labinventory-534903-20261125 |
| OBJECT_KEY | inventory.json |

BUCKET_NAME harus disesuaikan dengan bucket aktual
yang digunakan pada sesi deployment.

### 11.3 Deployment Package

Deployment package Week 14 mencakup source code dan
dependency Python untuk target Lambda Python 3.11
dengan architecture x86_64.

| Parameter | Validation Result |
|---|---|
| Filename | labinventory-week14-deployment.zip |
| Boto3 | 1.44.11 |
| Botocore | 1.44.16 |
| Total Files | 2274 |
| Compressed Size | 17.08 MiB |
| Uncompressed Size | 23.11 MiB |
| ZIP Integrity | PASS |
| Required Files | PASS |
| Source Code Consistency | PASS |
| AWS SDK CA Certificate Check | PASS |
| Forbidden File Check | PASS |
| Lambda Size Limits | PASS |
| Isolated Handler Validation | PASS |

SHA-256:

```text
01830f33d698abf7ca9a7fd149371e7b1ac0668b1bc4ff7432ae4ddadf3aa302
```

Checksum berlaku untuk deployment package yang telah
divalidasi. Package hasil build ulang dapat memiliki
checksum berbeda.

Deployment ZIP tidak dimasukkan ke repository publik.

Panduan pembuatan package tersedia pada
[Deployment Plan](docs/deployment-plan.md).

### 11.4 Deployment Procedure

1. Mengaktifkan AWS Academy Sandbox.
2. Memastikan region us-east-1.
3. Memeriksa atau membuat bucket Amazon S3.
4. Memastikan konfigurasi keamanan bucket.
5. Memeriksa objek inventory.json.
6. Memeriksa atau membuat AWS Lambda function.
7. Mengunggah deployment package Week 14.
8. Mengatur runtime, handler, dan environment variables.
9. Memeriksa execution role.
10. Menguji konektivitas Lambda dengan Amazon S3.
11. Mengonfigurasi Function URL dengan AWS_IAM.
12. Menjalankan automated HTTP API testing.
13. Menguji persistensi data dan failure recovery.
14. Memeriksa CloudWatch Logs.
15. Mengumpulkan bukti deployment dan pengujian.

Prosedur lengkap tersedia pada
[Deployment Plan](docs/deployment-plan.md).

## 12. Cloud Verification

### 12.1 Week 12 Baseline

| Verification | Result |
|---|---|
| AWS Lambda deployment | COMPLETED |
| Amazon S3 integration | VERIFIED |
| Lambda Test Event scenarios | PASS — 9/9 |
| Authenticated HTTP GET | PASS — HTTP 200 |
| S3 storage verification | PASS |
| CloudWatch monitoring | VERIFIED |
| Basic S3 security | VERIFIED |

Pada Week 12, seluruh operasi CRUD telah diuji melalui
Lambda Test Event.

Pengujian HTTP langsung melalui Function URL baru
mencakup metode GET.

Sesi sandbox Week 12 telah diakhiri sehingga
ketersediaan resource perlu diperiksa kembali.

### 12.2 Week 14 HTTP API Testing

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

| No. | Test Scenario | Expected Status |
|---|---|---:|
| 1 | Initial inventory read | 200 |
| 2 | Create barang | 201 |
| 3 | Verify created barang | 200 |
| 4 | Update barang | 200 |
| 5 | Verify updated barang | 200 |
| 6 | Invalid quantity | 400 |
| 7 | Delete nonexistent barang | 404 |
| 8 | Delete test barang | 200 |
| 9 | Verify deletion | 200 |
| 10 | Unsigned request | 403 |

Script telah melewati pengujian lokal menggunakan mock.

**Actual Week 14 HTTP Testing Status: PENDING**

### 12.3 Persistence Verification

Pengujian persistensi Week 14 direncanakan dengan:

1. Membuat barang melalui HTTP API.
2. Memastikan barang tersimpan pada Amazon S3.
3. Melakukan redeployment Lambda tanpa mengubah
   objek penyimpanan.
4. Membaca kembali barang melalui HTTP API.
5. Membandingkan ID dan atribut barang.
6. Membersihkan data pengujian.

Expected result: data tetap tersedia setelah
redeployment Lambda.

Pengujian tidak mencakup persistensi setelah seluruh
resource sandbox dihapus.

**Actual Persistence Testing Status: PENDING**

### 12.4 Failure and Recovery

Skenario pengujian menggunakan konfigurasi BUCKET_NAME
yang tidak valid untuk mensimulasikan kegagalan akses
penyimpanan.

Expected result:

- Kondisi normal menghasilkan HTTP 200.
- Konfigurasi tidak valid menghasilkan HTTP 500.
- Error tercatat pada CloudWatch.
- Konfigurasi dikembalikan ke nilai yang benar.
- Aplikasi kembali menghasilkan HTTP 200.

Skenario tidak memerlukan penghapusan data inventaris.

**Actual Failure and Recovery Status: PENDING**

### 12.5 Monitoring Verification

Target CloudWatch log group:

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

**Actual Week 14 Monitoring Status: PENDING**

## 13. Security and Data Consistency

### 13.1 Security Considerations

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

Konfigurasi cloud mengacu pada Week 12 dan akan
diverifikasi kembali pada deployment Week 14.

Execution role menggunakan role yang tersedia pada
AWS Academy Sandbox. Custom least-privilege policy
belum diterapkan secara penuh.

Credentials, access key, secret key, session token,
dan private key tidak boleh disimpan pada repository.

### 13.2 Storage Consistency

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

Mekanisme conditional writes telah diuji melalui
simulated AWS integration tests. Verifikasi aktual
pada AWS masih menunggu deployment Week 14.

## 14. Resource Cleanup

Setelah pengujian dan demonstrasi selesai:

1. Memastikan seluruh bukti pengujian tersimpan.
2. Memastikan video demonstrasi telah direkam.
3. Membersihkan data pengujian yang tidak diperlukan.
4. Memeriksa kebutuhan endpoint untuk penilaian.
5. Menghapus Function URL apabila diizinkan.
6. Menghapus Lambda function apabila diizinkan.
7. Menghapus objek dan bucket S3 apabila diizinkan.
8. Menghapus CloudWatch log group apabila diperlukan.
9. Mengakhiri sesi AWS Academy Sandbox.
10. Memeriksa status terminasi resource apabila tersedia.

Resource tidak boleh dihapus apabila masih diperlukan
untuk demonstrasi atau penilaian.

Penggunaan arsitektur serverless tidak berarti bahwa
biaya penggunaan resource selalu nol.

Prosedur lengkap tersedia pada
[Deployment Plan](docs/deployment-plan.md).

## 15. Project Documentation

| Document | Description |
|---|---|
| [Design Brief](docs/design-brief.md) | Gambaran umum, tujuan, dan ruang lingkup |
| [Architecture Design](docs/architecture.md) | Diagram dan konfigurasi arsitektur |
| [AWS Architecture Diagram](docs/architecture.png) | Diagram arsitektur dalam format PNG |
| [Editable Architecture Diagram](docs/architecture.drawio) | Diagram yang dapat diedit melalui draw.io |
| [Deployment Plan](docs/deployment-plan.md) | Package build, deployment, recovery, dan cleanup |
| [Testing Plan](docs/testing-plan.md) | Skenario dan hasil pengujian |
| [AWS Testing Guide](docs/aws-testing-guide.md) | Panduan operasional pengujian AWS Week 14 |
| [Demo Guide](docs/demo-guide.md) | Panduan narasi dan demonstrasi aplikasi |
| [Evidence Documentation](evidence/README.md) | Indeks bukti pengembangan dan implementasi |

Bukti dokumentasi yang telah dikumpulkan:

| Evidence Category | Total |
|---|---:|
| Week 12 evidence | 32 |
| Week 14 local evidence | 6 |
| Total | 38 |

Screenshot mentah disimpan secara lokal dan tidak
dimasukkan ke repository publik.

Bukti deployment AWS Week 14 akan ditambahkan setelah
pengujian aktual selesai.

## 16. Project Limitations and Trade-offs

LabInventory merupakan prototipe akademik dan belum
ditujukan untuk penggunaan produksi.

Batasan sistem meliputi:

- Belum memiliki antarmuka pengguna.
- Belum memiliki autentikasi pengguna pada level aplikasi.
- Belum mendukung pengelolaan peminjaman barang.
- Belum menyediakan fitur pelaporan inventaris.
- Penyimpanan menggunakan satu objek JSON.
- Setiap perubahan memerlukan pembacaan dan penulisan
  kembali data inventaris.
- Client perlu menangani konflik HTTP 409.
- Belum dilakukan load testing.
- Belum dilakukan performance benchmarking.
- Belum dilakukan penetration testing.
- Belum dilakukan audit least-privilege IAM secara penuh.
- Ketersediaan resource bergantung pada AWS Academy Sandbox.

Penggunaan Amazon S3 sebagai penyimpanan dipilih untuk
menjaga kesederhanaan implementasi prototipe.

Conditional writes mengurangi risiko lost update,
tetapi tidak menghilangkan keterbatasan skalabilitas
penyimpanan berbasis satu objek JSON.

Untuk kebutuhan produksi, penyimpanan dapat
dikembangkan menggunakan Amazon DynamoDB atau database
lain yang mendukung pengelolaan data secara granular.

## 17. Future Improvements

Pengembangan selanjutnya dapat mencakup:

- Penggunaan Amazon DynamoDB.
- Antarmuka pengguna berbasis web.
- Autentikasi dan otorisasi pengguna aplikasi.
- Role-based access control.
- Pencarian dan filter inventaris.
- Peminjaman dan pengembalian barang.
- Riwayat perubahan data.
- Pelaporan inventaris.
- Infrastructure as Code.
- Automated CI/CD pipeline.
- Pengujian keamanan dan performa.
- Penerapan IAM least privilege.

Fitur tersebut merupakan usulan pengembangan dan belum
termasuk dalam implementasi aktual.

## 18. Current Project Status

### Week 12

- [x] Architecture design.
- [x] Local implementation.
- [x] Initial AWS deployment.
- [x] Lambda functional testing.
- [x] Authenticated HTTP GET verification.
- [x] Initial documentation and submission.

### Week 14

- [x] Project baseline audit.
- [x] Application reliability improvements.
- [x] Storage consistency improvements.
- [x] Automated testing — 78/78 passed.
- [x] Automated HTTP API testing script.
- [x] Deployment package preparation.
- [x] Deployment package validation.
- [x] AWS configuration planning.
- [ ] Final supporting documentation.
- [ ] AWS redeployment.
- [ ] Live HTTP CRUD testing.
- [ ] Persistence after redeployment.
- [ ] Failure and recovery verification.
- [ ] Security and monitoring verification.
- [ ] Final as-built architecture.
- [ ] Demo video.
- [ ] Resource cleanup.
- [ ] Final repository review.
- [ ] Final submission.

**Overall Week 14 Status: IN PROGRESS**

Persiapan implementasi lokal dan deployment package
telah berhasil diselesaikan.

Deployment dan pengujian AWS aktual Week 14 akan
dilakukan setelah seluruh persiapan dokumentasi
pendukung selesai.

Status akhir akan diperbarui berdasarkan hasil
deployment dan bukti pengujian aktual.

---

## Repository

https://github.com/aurelia-mutiah/labinventory-cloud

Developed for Cloud Computing coursework.

Track C — Serverless Architecture.
