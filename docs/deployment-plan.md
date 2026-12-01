
# Deployment Plan — LabInventory

## 1. Deployment Objective

LabInventory merupakan sistem inventaris barang laboratorium
berbasis cloud yang dikembangkan menggunakan Track C — Serverless
pada AWS Academy Cloud Foundations Sandbox Lingkungan Hidup.

Deployment Week 14 bertujuan menyelesaikan implementasi aplikasi
yang telah dikembangkan pada Week 12.

Tujuan deployment meliputi:

- Menjalankan aplikasi CRUD pada AWS Lambda.
- Menyimpan data inventaris secara persisten pada Amazon S3.
- Menyediakan REST API melalui Lambda Function URL.
- Menerapkan autentikasi AWS IAM dan HTTPS.
- Memvalidasi seluruh operasi CRUD melalui HTTP langsung.
- Memverifikasi persistensi data setelah redeployment.
- Memverifikasi penanganan kegagalan dan pemulihan aplikasi.
- Menerapkan conditional writes untuk mengurangi risiko lost update.
- Memverifikasi pencatatan log melalui Amazon CloudWatch.
- Menyiapkan dokumentasi dan demonstrasi final Week 14.

## 2. Deployment Environment

| Parameter | Target Configuration |
|---|---|
| Project | LabInventory |
| Architecture Track | Track C — Serverless |
| Cloud Provider | Amazon Web Services |
| Environment | AWS Academy Cloud Foundations Sandbox Lingkungan Hidup |
| Region | US East (N. Virginia) |
| Region Code | us-east-1 |
| Compute | AWS Lambda |
| Persistent Storage | Amazon S3 |
| Access Control | AWS IAM |
| HTTP Interface | Lambda Function URL |
| Authentication | AWS Signature Version 4 |
| Monitoring | Amazon CloudWatch |
| Deployment Method | ZIP Package |
| Programming Language | Python 3.11 |
| Runtime Architecture | x86_64 |

Implementasi menggunakan pendekatan serverless dengan Lambda
Function URL dan Amazon S3 sebagai adaptasi Track C.

Aplikasi tidak memerlukan EC2, RDS, API Gateway, DynamoDB,
maupun custom VPC dalam rancangan saat ini.

## 3. Deployment Prerequisites

### 3.1 Local Environment

- Python 3.11.
- Python virtual environment.
- Git dan GitHub.
- Source code aplikasi.
- Dependency sesuai requirements.txt.
- Automated test suite.
- Deployment ZIP yang telah divalidasi.
- Script pengujian HTTP API.

### 3.2 AWS Environment

- Akses AWS Academy Cloud Foundations Sandbox.
- Sesi sandbox aktif.
- Akses AWS Management Console.
- Akses layanan AWS Lambda dan Amazon S3.
- Execution role yang diizinkan oleh sandbox.
- Akses CloudWatch Logs.
- AWS session credentials yang masih berlaku.
- Region AWS yang sesuai.

### 3.3 Local Validation Results

| Validation | Result |
|---|---|
| Inventory and storage tests | PASS — 30/30 |
| Simulated AWS integration tests | PASS — 30/30 |
| HTTP API script tests | PASS — 18/18 |
| Total automated tests | PASS — 78/78 |
| Python dependency validation | PASS |
| Deployment SDK compatibility | PASS |
| Regression testing with deployment SDK | PASS — 78/78 |
| Deployment ZIP integrity | PASS |
| Source code consistency | PASS |
| Isolated Lambda handler imports | PASS |

Pengujian lokal telah berhasil diselesaikan sebelum
redeployment Week 14.

Pengujian integrasi AWS lokal menggunakan simulasi dan
tidak menggantikan pengujian pada layanan AWS aktual.

## 4. AWS Resource Configuration

Konfigurasi berikut mengacu pada implementasi Week 12
dan menjadi target deployment Week 14.

Ketersediaan resource dan konfigurasi aktual harus
diverifikasi kembali ketika sandbox diaktifkan.

### 4.1 Amazon S3

| Parameter | Target Configuration |
|---|---|
| Bucket Name | labinventory-534903-20261125 |
| Region | us-east-1 |
| Object Key | inventory.json |
| Data Format | JSON |
| Block All Public Access | On |
| Default Encryption | SSE-S3 |

Amazon S3 digunakan sebagai penyimpanan utama data inventaris.

Data awal untuk lingkungan pengujian baru:

```json
[]
```

Objek inventory.json hanya diinisialisasi apabila belum
tersedia. Data yang sudah ada tidak boleh ditimpa tanpa
pemeriksaan dan persetujuan.

Apabila nama bucket sebelumnya tidak tersedia, gunakan
nama bucket unik yang diizinkan dan sesuaikan BUCKET_NAME.

### 4.2 AWS Lambda

| Parameter | Target Configuration |
|---|---|
| Function Name | labinventory-crud |
| Runtime | Python 3.11 |
| Architecture | x86_64 |
| Memory | 128 MB |
| Timeout | 15 seconds |
| Ephemeral Storage | 512 MB |
| Handler | src.lambda_function.lambda_handler |
| Execution Role | LabRole |
| Deployment Type | ZIP Package |

Lambda menjalankan routing request, validasi input,
logika bisnis, operasi CRUD, validasi data tersimpan,
dan penanganan kesalahan aplikasi.

### 4.3 Environment Variables

| Variable | Target Value |
|---|---|
| BUCKET_NAME | labinventory-534903-20261125 |
| OBJECT_KEY | inventory.json |

Environment variables digunakan agar konfigurasi
penyimpanan tidak ditanamkan langsung pada source code.

Nama bucket harus disesuaikan dengan resource aktual.

AWS access key, secret key, dan session token tidak
disimpan dalam environment variables aplikasi.

### 4.4 AWS IAM

Execution role yang direncanakan adalah LabRole,
yaitu role yang disediakan oleh AWS Academy Sandbox.

Izin yang diperlukan aplikasi meliputi:

- s3:GetObject untuk membaca data inventaris.
- s3:PutObject untuk menyimpan data inventaris.
- logs:CreateLogGroup untuk membuat log group.
- logs:CreateLogStream untuk membuat log stream.
- logs:PutLogEvents untuk mengirimkan log aplikasi.

Client yang mengakses Function URL juga memerlukan
izin invocation yang sesuai dengan konfigurasi AWS IAM,
termasuk lambda:InvokeFunctionUrl dan
lambda:InvokeFunction apabila dipersyaratkan.

Implementasi menggunakan role yang tersedia pada sandbox.
Custom least-privilege IAM policy belum diterapkan
secara penuh karena menyesuaikan batasan lingkungan lab.

### 4.5 Lambda Function URL

| Parameter | Target Configuration |
|---|---|
| Interface | Lambda Function URL |
| Authentication | AWS_IAM |
| Invoke Mode | BUFFERED |
| Protocol | HTTPS |
| CORS | Not enabled |
| Request Signing | AWS Signature Version 4 |

Function URL menyediakan antarmuka HTTPS terautentikasi.

Alamat endpoint aktual digunakan pada sesi pengujian
dan tidak ditanamkan langsung pada source code.

### 4.6 Amazon CloudWatch

Target log group:

```text
/aws/lambda/labinventory-crud
```

CloudWatch digunakan untuk mencatat:

- HTTP method dan request path.
- HTTP response status.
- Informasi eksekusi Lambda.
- START, END, dan REPORT.
- Durasi eksekusi.
- Penggunaan memori.
- Storage errors.
- Storage conflicts.

Aplikasi menggunakan level INFO untuk response sukses,
WARNING untuk client errors, dan ERROR untuk server errors.

## 5. Deployment Package

### 5.1 Source Code Structure

```text
src/
    __init__.py
    inventory.py
    lambda_function.py
    s3_storage.py
    storage.py
```

Deployment package Week 14 mencakup source code aplikasi
dan dependency Python yang dibutuhkan oleh AWS Lambda.

### 5.2 Dependency Configuration

| Dependency | Tested Version |
|---|---|
| Python | 3.11 |
| boto3 | 1.44.11 |
| botocore | 1.44.16 |
| jmespath | 1.1.0 |
| s3transfer | 0.19.3 |
| python-dateutil | 2.9.0.post0 |
| urllib3 | 2.8.0 |
| six | 1.17.0 |

Boto3 ditetapkan melalui requirements.txt.

Versi dependency transitif pada tabel merupakan versi
yang digunakan dalam deployment package yang telah diuji.
Pembuatan ulang package dapat menghasilkan versi transitif
yang berbeda apabila tidak dikunci secara terpisah.

### 5.3 Package Build Procedure

Jalankan dari root repository menggunakan PowerShell
dan Python virtual environment.

Gunakan folder deployment-package yang masih kosong
untuk pembuatan package baru.

```powershell
New-Item -ItemType Directory -Path .\deployment-package
```

Instal dependency untuk target Python 3.11 dan x86_64:

```powershell
python -m pip install --platform manylinux2014_x86_64 --implementation cp --python-version 3.11 --only-binary=:all: --no-compile --target .\deployment-package -r .\requirements.txt
```

Salin source code aplikasi:

```powershell
New-Item -ItemType Directory -Path .\deployment-package\src
Copy-Item -Path .\src\*.py -Destination .\deployment-package\src\
```

Buat ZIP menggunakan Python:

```powershell
@'
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

source = Path("deployment-package")
output = Path("labinventory-week14-deployment.zip")

with ZipFile(output, "x", ZIP_DEFLATED) as archive:
    for file in sorted(source.rglob("*")):
        if not file.is_file():
            continue

        relative = file.relative_to(source)

        if relative.parts[0] == "bin":
            continue

        if "__pycache__" in relative.parts:
            continue

        if file.suffix in {".pyc", ".pyo"}:
            continue

        archive.write(file, relative.as_posix())

print("Deployment package created:", output)
'@ | python -
```

Mode x digunakan untuk mencegah penimpaan ZIP
yang sudah tersedia.

Folder src dan dependency harus berada pada root ZIP.

Deployment package, virtual environment, dan screenshot
mentah tidak dimasukkan ke repository publik.

### 5.4 Validated Deployment Package

| Parameter | Actual Local Result |
|---|---|
| Filename | labinventory-week14-deployment.zip |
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

Pemeriksaan checksum dapat dilakukan menggunakan:

```powershell
Get-FileHash .\labinventory-week14-deployment.zip -Algorithm SHA256
```

Checksum berlaku untuk package yang telah divalidasi.
Pembuatan ulang package dapat menghasilkan checksum berbeda.

Pemeriksaan forbidden files dilakukan berdasarkan nama
dan ekstensi file dengan pengecualian sertifikat CA
publik bawaan botocore. Pemeriksaan ini bukan audit
keamanan menyeluruh terhadap seluruh isi arsip.

### 5.5 Local Deployment Evidence

- w14_02_final_automated_testing.png
- w14_03_complete_regression_testing.png
- w14_04_final_regression_testing.png
- w14_05_deployment_sdk_testing.png
- w14_06_deployment_zip_validation.png
- w14_07_deployment_handler_validation.png

## 6. Deployment Procedure

### Phase 1 — Sandbox Environment Preparation

1. Membuka AWS Academy Cloud Foundations.
2. Membuka Sandbox Lingkungan Hidup.
3. Menjalankan sesi sandbox.
4. Membuka AWS Management Console.
5. Memastikan region us-east-1.
6. Memeriksa ketersediaan resource Week 12.

Status Week 14: PENDING.

### Phase 2 — Storage Provisioning

1. Membuka layanan Amazon S3.
2. Memeriksa bucket LabInventory sebelumnya.
3. Membuat bucket apabila belum tersedia.
4. Memastikan Block All Public Access aktif.
5. Memastikan default encryption menggunakan SSE-S3.
6. Memeriksa keberadaan objek inventory.json.
7. Menginisialisasi objek dengan array kosong hanya
   apabila objek belum tersedia.
8. Memastikan data inventaris dapat dibaca.

Status Week 14: PENDING.

### Phase 3 — Compute Provisioning and Redeployment

1. Membuka layanan AWS Lambda.
2. Memeriksa function labinventory-crud.
3. Membuat function apabila belum tersedia.
4. Memastikan runtime Python 3.11.
5. Memastikan architecture x86_64.
6. Memastikan execution role yang diizinkan.
7. Mengunggah labinventory-week14-deployment.zip.
8. Mengatur handler.
9. Memastikan memory dan timeout sesuai konfigurasi.
10. Memeriksa environment variables.
11. Menyimpan konfigurasi.
12. Memastikan deployment berhasil.

Status Week 14: PENDING.

### Phase 4 — IAM and Service Connectivity

1. Memeriksa execution role Lambda.
2. Memeriksa izin akses Amazon S3.
3. Memeriksa izin pencatatan CloudWatch.
4. Menjalankan Lambda Test Event.

Initial test event:

```json
{
    "httpMethod": "GET",
    "path": "/barang"
}
```

Expected result:

- HTTP status code 200.
- Response JSON valid.
- Data inventaris dapat dibaca dari Amazon S3.

Status Week 14: PENDING.

### Phase 5 — HTTP Interface Configuration

1. Membuka konfigurasi Lambda Function URL.
2. Memeriksa Function URL yang sudah tersedia.
3. Membuat Function URL apabila belum tersedia.
4. Memastikan authentication type AWS_IAM.
5. Memastikan invoke mode BUFFERED.
6. Memastikan izin invocation sesuai.
7. Menyalin endpoint aktual untuk pengujian.

Status Week 14: PENDING.

### Phase 6 — Live HTTP API Testing

Pengujian dilakukan melalui AWS CloudShell atau
lingkungan lain yang memiliki AWS session credentials
yang valid.

Script pengujian tersedia pada:

```text
scripts/api_test.py
```

Script menggunakan AWS Signature Version 4 dan
credential provider chain dari AWS SDK.

Pemeriksaan identitas AWS:

```bash
aws sts get-caller-identity
```

Setelah repository dan dependency tersedia pada
lingkungan pengujian, jalankan:

```bash
python3 scripts/api_test.py \
  --url "https://YOUR_FUNCTION_URL.lambda-url.us-east-1.on.aws/" \
  --region us-east-1
```

Ganti placeholder dengan Function URL aktual.

| No. | Test Scenario | Expected HTTP Status |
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
| 10 | Unsigned HTTP request | 403 |

Script menggunakan data pengujian dengan nama unik
dan mencoba membersihkan barang pengujian yang ID-nya
berhasil diperoleh apabila terjadi kegagalan.

Apabila cleanup otomatis gagal, data pengujian perlu
diperiksa dan dibersihkan secara manual.

Status Week 14: PENDING.

### Phase 7 — Persistence Verification

Tujuan pengujian adalah membuktikan bahwa data tidak
bergantung pada penyimpanan lokal execution environment
AWS Lambda.

Prosedur:

1. Membuat satu barang pengujian melalui HTTP API.
2. Mencatat ID dan atribut barang.
3. Memastikan barang tersimpan pada Amazon S3.
4. Melakukan redeployment Lambda menggunakan package
   yang sama tanpa mengubah objek penyimpanan.
5. Menunggu pembaruan Lambda selesai.
6. Membaca kembali data melalui HTTP API.
7. Membandingkan ID dan atribut dengan data sebelumnya.
8. Menghapus barang pengujian setelah verifikasi.

Expected result:

Data inventaris tetap tersedia dan konsisten setelah
redeployment Lambda.

Pengujian ini menggunakan redeployment sebagai
mekanisme pembaruan execution environment pada
arsitektur serverless, bukan restart server manual.

Pengujian tidak mengklaim bahwa data tetap tersedia
setelah seluruh resource sandbox dihapus.

Status Week 14: PENDING.

### Phase 8 — Failure and Recovery Verification

Skenario yang direncanakan adalah kegagalan akses
penyimpanan akibat konfigurasi bucket yang tidak valid.

Prosedur:

1. Memastikan aplikasi dalam kondisi normal.
2. Mencatat konfigurasi BUCKET_NAME yang benar.
3. Mengubah sementara BUCKET_NAME menjadi nama bucket
   pengujian yang telah dipastikan tidak tersedia.
4. Menunggu pembaruan konfigurasi selesai.
5. Mengirim request GET /barang.
6. Memverifikasi response HTTP 500.
7. Memeriksa error pada CloudWatch.
8. Mengembalikan BUCKET_NAME ke nilai yang benar.
9. Menunggu pembaruan konfigurasi selesai.
10. Mengirim ulang request GET /barang.
11. Memverifikasi response HTTP 200 dan data yang benar.

Skenario ini tidak memerlukan penghapusan bucket,
perubahan IAM role, atau penghapusan data inventaris.

Konfigurasi yang benar harus segera dikembalikan
setelah skenario kegagalan selesai.

Status Week 14: PENDING.

### Phase 9 — Monitoring and Final Storage Verification

1. Membuka CloudWatch log group Lambda.
2. Memeriksa log request aplikasi.
3. Memeriksa response status.
4. Memeriksa log skenario kegagalan.
5. Memeriksa log setelah pemulihan.
6. Memeriksa isi akhir objek inventory.json.
7. Memastikan data pengujian telah dibersihkan.
8. Mengumpulkan bukti pengujian aktual.

Status Week 14: PENDING.

### Phase 10 — Final Demonstration and Cleanup

1. Memastikan seluruh pengujian wajib selesai.
2. Merekam demonstrasi aplikasi selama 3–5 menit.
3. Menunjukkan endpoint, CRUD, data tersimpan,
   resource AWS, dan bukti pengujian.
4. Menjelaskan arsitektur dan trade-offs.
5. Menyimpan dokumentasi final.
6. Memeriksa keamanan repository.
7. Melakukan cleanup sesuai ketentuan penilaian.
8. Mengakhiri sesi sandbox.

Status Week 14: PENDING.

## 7. Security and Network Configuration

Konfigurasi dan mekanisme keamanan meliputi:

- S3 Block All Public Access.
- Default encryption menggunakan SSE-S3.
- Lambda execution role.
- Function URL dengan autentikasi AWS_IAM.
- Komunikasi melalui HTTPS.
- AWS Signature Version 4.
- Validasi input aplikasi.
- Validasi struktur data tersimpan.
- Generic error response untuk internal errors.
- Pengecualian credentials dan file sensitif dari Git.
- Pengujian request tanpa autentikasi.
- Pencatatan log tanpa menampilkan credentials.

### 7.1 Storage Consistency

LabInventory menggunakan satu objek JSON sebagai
penyimpanan data inventaris.

Untuk mengurangi risiko lost update akibat request
yang berjalan bersamaan, implementasi Week 14
menggunakan optimistic concurrency control.

Mekanisme yang digunakan:

- Membaca ETag objek ketika data diambil.
- Menggunakan IfMatch ketika memperbarui objek.
- Menggunakan IfNoneMatch ketika membuat objek baru.
- Menolak perubahan apabila versi objek telah berubah.
- Mengembalikan HTTP 409 ketika terjadi konflik.
- Meminta client mengulangi request setelah konflik.

Conditional writes telah diuji melalui simulated AWS
integration tests. Verifikasi aktual pada AWS masih
menunggu sesi deployment Week 14.

### 7.2 Architecture Limitations

- Penyimpanan satu objek JSON memiliki keterbatasan
  skalabilitas dibandingkan database khusus.
- Setiap perubahan memerlukan pembacaan dan penulisan
  kembali data inventaris.
- Client perlu menangani HTTP 409 dan mengulang request
  apabila terjadi konflik.
- Autentikasi menggunakan AWS IAM, bukan akun pengguna
  aplikasi tersendiri.
- LabRole belum menerapkan custom least-privilege
  policy secara penuh.
- Resource dan endpoint bergantung pada ketersediaan
  AWS Academy Sandbox.

## 8. Cost Management

Arsitektur serverless dipilih untuk menghindari
kebutuhan server virtual yang berjalan terus-menerus.

Pengendalian penggunaan resource meliputi:

- Lambda memory 128 MB.
- Lambda timeout 15 seconds.
- Penyimpanan data pengujian berukuran kecil.
- Penggunaan satu objek inventaris.
- Pengujian sesuai kebutuhan.
- Tidak membuat resource yang tidak diperlukan.
- Memantau penggunaan kredit sandbox.
- Melakukan cleanup setelah demonstrasi dan penilaian
  sesuai ketentuan lab.

Biaya aktual bergantung pada penggunaan resource
dan ketentuan AWS Academy Sandbox.

Implementasi tidak mengklaim biaya penggunaan nol.

## 9. Troubleshooting

| Issue | Possible Cause | Recommended Action |
|---|---|---|
| AccessDenied | Izin IAM tidak sesuai | Periksa execution role dan izin invocation |
| NoSuchBucket | Nama bucket tidak sesuai | Periksa BUCKET_NAME |
| NoSuchKey | Objek tidak tersedia | Periksa OBJECT_KEY dan kondisi data |
| ImportModuleError | Struktur ZIP atau handler salah | Periksa package dan handler |
| Dependency error | SDK tidak kompatibel | Gunakan package yang telah divalidasi |
| Lambda timeout | Eksekusi melebihi batas waktu | Periksa timeout dan CloudWatch |
| HTTP 400 | Input tidak valid | Periksa request body |
| HTTP 403 | Autentikasi atau izin tidak sesuai | Periksa credentials, IAM, dan SigV4 |
| HTTP 404 | Barang atau endpoint tidak tersedia | Periksa ID dan path |
| HTTP 405 | Method tidak didukung | Periksa HTTP method |
| HTTP 409 | Konflik perubahan data | Ulangi request dengan kondisi terbaru |
| HTTP 500 | Storage atau internal error | Periksa CloudWatch dan konfigurasi |

Tabel merupakan panduan troubleshooting, bukan daftar
kesalahan yang seluruhnya telah terjadi pada AWS aktual.

## 10. Rollback and Recovery Plan

Apabila deployment mengalami kegagalan:

1. Memeriksa CloudWatch Logs.
2. Memeriksa konfigurasi Lambda.
3. Memeriksa environment variables.
4. Memeriksa execution role.
5. Memeriksa integritas deployment ZIP.
6. Menggunakan package atau commit yang stabil.
7. Mengunggah kembali package yang sesuai.
8. Menjalankan pengujian konektivitas.
9. Menjalankan kembali pengujian CRUD.

Pemulihan data menggunakan salinan data valid
apabila tersedia.

Objek inventaris tidak boleh diinisialisasi ulang
tanpa pemeriksaan terhadap data sebelumnya.

Pengujian failure and recovery aktual direncanakan
pada Phase 8 deployment Week 14.

Status actual recovery testing: PENDING.

## 11. Resource Cleanup Plan

Cleanup dilakukan setelah pengujian, dokumentasi,
dan demonstrasi selesai.

Tahapan:

1. Memastikan seluruh bukti pengujian tersimpan.
2. Memastikan source code dan dokumentasi tersedia.
3. Memastikan video demonstrasi telah direkam.
4. Menghapus data pengujian yang tidak diperlukan.
5. Memeriksa kebutuhan akses endpoint untuk penilaian.
6. Menghapus Function URL apabila diizinkan.
7. Menghapus Lambda function apabila diizinkan.
8. Menghapus objek dan bucket S3 apabila diizinkan.
9. Menghapus CloudWatch log group apabila diperlukan.
10. Mengakhiri sesi sandbox sesuai ketentuan lab.
11. Memeriksa status terminasi resource apabila tersedia.

Resource tidak boleh dihapus sebelum kebutuhan
demonstrasi dan penilaian dipastikan selesai.

Status cleanup Week 14: PENDING.

## 12. Deployment Acceptance Criteria

| Acceptance Criteria | Week 14 Status |
|---|---|
| Track C serverless architecture selected | COMPLETED |
| Local implementation | COMPLETED |
| Automated tests | PASS — 78/78 |
| Deployment SDK validation | PASS |
| Deployment package validation | PASS |
| Isolated handler validation | PASS |
| AWS environment availability | PENDING |
| S3 provisioning and security | PENDING |
| Lambda deployment | PENDING |
| IAM configuration | PENDING |
| Authenticated HTTPS connectivity | PENDING |
| Live HTTP CRUD testing | PENDING |
| Negative HTTP testing | PENDING |
| Unauthorized request rejection | PENDING |
| Persistence after redeployment | PENDING |
| Failure and recovery testing | PENDING |
| CloudWatch monitoring verification | PENDING |
| Final architecture documentation | PENDING |
| Demo video | PENDING |
| Resource cleanup | PENDING |

Status PENDING menunjukkan bahwa verifikasi aktual
Week 14 belum dilakukan atau belum didokumentasikan.

## 13. Deployment Status

### 13.1 Week 12 Baseline

Implementasi awal Week 12 telah menghasilkan:

- Deployment AWS Lambda dan Amazon S3.
- Pengujian lokal sebanyak 35/35 tests.
- Pengujian Lambda Test Event sebanyak 9/9 scenarios.
- Konektivitas HTTP GET dengan response 200.
- Konfigurasi keamanan dasar Amazon S3.
- Autentikasi Function URL menggunakan AWS_IAM.
- Pencatatan log melalui Amazon CloudWatch.
- Verifikasi isi objek inventaris setelah pengujian.

Operasi POST, PUT, dan DELETE pada Week 12 diuji
melalui Lambda Test Event, bukan HTTP langsung.

Sesi sandbox Week 12 telah diakhiri. Ketersediaan
resource sebelumnya perlu diperiksa kembali.

Dokumentasi dan riwayat implementasi Week 12
dipertahankan melalui riwayat Git.

### 13.2 Week 14 Current Status

| Component | Status |
|---|---|
| Local application enhancement | COMPLETED |
| Automated testing | PASS — 78/78 |
| HTTP API testing script | COMPLETED |
| Deployment package preparation | COMPLETED |
| Deployment package validation | PASS |
| AWS configuration planning | COMPLETED |
| AWS redeployment | PENDING |
| Live HTTP API verification | PENDING |
| Persistence verification | PENDING |
| Failure and recovery verification | PENDING |
| Monitoring verification | PENDING |
| Final documentation | IN PROGRESS |
| Demo video | PENDING |
| Resource cleanup | PENDING |

**Overall Week 14 Deployment Status: IN PROGRESS**

Persiapan implementasi lokal dan deployment package
telah berhasil diselesaikan.

Deployment dan pengujian aktual Week 14 akan dilakukan
setelah seluruh persiapan lokal dan dokumentasi
pendukung selesai.

Hasil aktual AWS akan diperbarui berdasarkan bukti
pengujian yang diperoleh pada sesi deployment final.
