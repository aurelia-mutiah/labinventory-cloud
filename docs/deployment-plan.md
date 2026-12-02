# Deployment Plan — LabInventory

Deployment AWS terverifikasi pada 2 Desember 2026. Sesi sandbox telah diakhiri; prosedur berikut ditujukan untuk reproduksi pada sesi aktif yang sah.

## 1. Deployment Environment

| Parameter | Verified Configuration (Week 14) |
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

## 2. Prerequisites

Python 3.11, Git, virtual environment, dependencies dari `requirements.txt`, sesi AWS Academy aktif, izin Lambda, S3, CloudWatch dan invocation Function URL. Jalankan `python -m unittest discover -s tests -v` sebelum deployment.

## 3. AWS Resource Configuration

Konfigurasi berikut telah digunakan pada deployment Week 14 tanggal 2 Desember 2026.

Ketersediaan resource dan konfigurasi aktual harus
diverifikasi kembali ketika sandbox diaktifkan.

### 3.1 Amazon S3

| Parameter | Verified Configuration (Week 14) |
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

### 3.2 AWS Lambda

| Parameter | Verified Configuration (Week 14) |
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

### 3.3 Environment Variables

| Variable | Verified Value (Week 14) |
|---|---|
| BUCKET_NAME | labinventory-534903-20261125 |
| OBJECT_KEY | inventory.json |

Environment variables digunakan agar konfigurasi
penyimpanan tidak ditanamkan langsung pada source code.

Nama bucket harus disesuaikan dengan resource aktual.

AWS access key, secret key, dan session token tidak
disimpan dalam environment variables aplikasi.

### 3.4 AWS IAM

Execution role yang digunakan adalah LabRole,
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

### 3.5 Lambda Function URL

| Parameter | Verified Configuration (Week 14) |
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

### 3.6 Amazon CloudWatch

Log group aktual:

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

## 4. Deployment Package

### 4.1 Source Code Structure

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

### 4.2 Dependency Configuration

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

### 4.3 Package Build Procedure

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

### 4.4 Validated Deployment Package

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

## 5. Deployment Procedure

### Phase 1 — Sandbox Environment Preparation

1. Membuka AWS Academy Cloud Foundations.
2. Membuka Sandbox Lingkungan Hidup.
3. Menjalankan sesi sandbox.
4. Membuka AWS Management Console.
5. Memastikan region us-east-1.
6. Memeriksa ketersediaan resource Week 12.

Status Week 14: PASS — Sandbox aktif dan region us-east-1 terverifikasi.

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

Status Week 14: PASS — Bucket dan inventory.json tersedia; Block All Public Access dan SSE-S3 terverifikasi.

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

Status Week 14: PASS — Package diunggah, function Active dan Last update status Successful.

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

Status Week 14: PASS — LabRole mendukung akses S3 dan CloudWatch; direct Lambda Test Event GET menghasilkan statusCode 200 (bukan HTTP langsung).

### Phase 5 — HTTP Interface Configuration

1. Membuka konfigurasi Lambda Function URL.
2. Memeriksa Function URL yang sudah tersedia.
3. Membuat Function URL apabila belum tersedia.
4. Memastikan authentication type AWS_IAM.
5. Memastikan invoke mode BUFFERED.
6. Memastikan izin invocation sesuai.
7. Menyalin endpoint aktual untuk pengujian.

Status Week 14: PASS — Function URL AWS_IAM, BUFFERED; signed GET HTTP 200.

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

Status Week 14: PASS — Dua eksekusi live HTTP suite masing-masing 10/10, termasuk unsigned GET 403.

### Verification after deployment

Ikuti [Testing Plan](testing-plan.md) untuk persistensi, failure/recovery, security dan monitoring. Pastikan konfigurasi sementara dikembalikan sebelum cleanup.

## 6. Cost Management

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

## 7. Troubleshooting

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

## 8. Rollback and Recovery Plan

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

Pengujian failure/recovery aktual berhasil melalui pemulihan BUCKET_NAME, bukan rollback package.

Status actual recovery testing: PASS — 200 → 500 → 200, data tetap identik.

## 9. Resource Cleanup

Simpan bukti pengujian dan pastikan kebutuhan akses endpoint telah selesai sebelum menghapus resource. Hapus hanya data uji dan resource milik proyek.

### 9.1 Test Data Cleanup Procedure

Prosedur berikut merupakan panduan reproduksi, bukan perintah yang perlu dijalankan kembali setelah sesi Week 14 berakhir.

Gunakan CloudShell pada sesi AWS yang aktif, dari root repository dengan dependency yang telah diinstal. Masukkan Function URL aktual dan ID barang uji milik sendiri:

```bash
read -r -p 'Function URL: ' FUNCTION_URL
read -r -p 'Test record ID: ' TEST_ID
export FUNCTION_URL TEST_ID
```

Periksa data terlebih dahulu:

```bash
python - <<'PY'
import os
from scripts.api_test import APIClient
client = APIClient(os.environ['FUNCTION_URL'], 'us-east-1')
status, body = client.request('GET', '/barang')
print(status, body)
PY
```

Pastikan ID tersebut benar-benar merupakan barang sintetis yang dibuat untuk pengujian. Setelah dikonfirmasi, hapus melalui API terautentikasi:

```bash
python - <<'PY'
import os
from urllib.parse import quote
from scripts.api_test import APIClient
client = APIClient(os.environ['FUNCTION_URL'], 'us-east-1')
status, body = client.request('DELETE', '/barang/' + quote(os.environ['TEST_ID'], safe=''))
print(status, body)
if status != 200:
    raise SystemExit('Check deletion result before proceeding')
status, body = client.request('GET', '/barang')
print(status, body)
assert status == 200
assert all(item['id_barang'] != os.environ['TEST_ID'] for item in body['data'])
PY
```

Periksa isi objek S3 tanpa menimpanya:

```bash
aws s3 cp s3://labinventory-534903-20261125/inventory.json - --region us-east-1
```

Sesuaikan nama bucket apabila deployment berikutnya menggunakan resource berbeda. Inventaris hanya diharapkan kosong apabila tidak terdapat barang lain. Jangan memaksa objek menjadi `[]` untuk memperoleh hasil pengujian yang diinginkan.

### 9.2 Configuration Restoration

Pastikan konfigurasi sementara dari pengujian telah dikembalikan:

| Parameter | Final Week 14 Value |
|---|---|
| Memory | 128 MB |
| Timeout | 15 seconds |
| BUCKET_NAME | labinventory-534903-20261125 |
| OBJECT_KEY | inventory.json |
| Function URL authentication | AWS_IAM |

Periksa status update Lambda dan lakukan signed GET untuk memastikan aplikasi kembali berfungsi sebelum sesi diakhiri. Jangan menonaktifkan autentikasi untuk mempermudah verifikasi.

### 9.3 Resource Cleanup and End Lab

Untuk deployment berikutnya, lakukan penghapusan manual hanya apabila diizinkan oleh ketentuan sandbox dan kebutuhan akses penilaian telah selesai. Pastikan setiap resource merupakan milik project, bukan resource bersama.

Urutan yang disarankan jika penghapusan manual diperlukan dan diizinkan:

1. Hapus Function URL untuk menghentikan akses endpoint.
2. Hapus Lambda function milik project.
3. Setelah data dan bukti yang diperlukan disimpan, hapus objek S3 milik project dan bucket khusus project. Periksa versi objek apabila versioning aktif.
4. Hapus log group khusus project apabila log tidak lagi diperlukan untuk penilaian.
5. Jangan menghapus LabRole atau resource bawaan sandbox.
6. Akhiri sesi melalui End Lab sesuai ketentuan AWS Academy.
7. Catat status terminasi yang benar-benar terlihat. Jika tersedia, periksa hasil cleanup tanpa memulai sesi baru semata-mata untuk memperoleh screenshot.

End Lab tidak boleh disamakan dengan bukti bahwa setiap resource telah terhapus. Jangan menggunakan Reset Lab sebagai pengganti End Lab tanpa instruksi yang sesuai.

### 9.4 Actual cleanup — 2 Desember 2026

Record `BRG-FE9FE2EFC83E` (Digital Oscilloscope) dihapus melalui DELETE HTTP 200. Signed GET akhir HTTP 200, total 0, dan objek S3 `[]`. Konfigurasi Lambda kembali ke 128 MB, timeout 15 detik dan bucket asli. End Lab menampilkan pesan resource sedang diterminasi. Penghapusan manual Function URL, Lambda, S3 dan log group tidak dilakukan karena waktu sesi hampir habis. Penyelesaian terminasi dan biaya akhir belum terverifikasi. Endpoint lama tidak dijamin tersedia.

## 10. Deployment Results

| Verification | Actual result |
|---|---|
| Local and simulated tests | 78/78 PASS |
| Deployment package validation | PASS |
| AWS Lambda and S3 integration | PASS |
| Signed HTTP CRUD and negative tests | 10/10 PASS, termasuk regression 10/10 |
| Persistence | PASS — memory 128 → 256 → 128 MB; data identik, log stream baru dan INIT_START |
| Failure/recovery | PASS — HTTP 200 → 500 → 200; NoSuchBucket tercatat, data identik |
| Security | AWS_IAM, unsigned GET 403, S3 Block All Public Access, SSE-S3 |
| Monitoring | CloudWatch success/error/recovery logs verified |
| Cleanup | Data uji dihapus; terminasi dimulai, penyelesaian belum terverifikasi |

LabRole menggunakan izin sandbox yang luas, bukan custom least-privilege policy. Conditional writes diuji melalui simulasi dan operasi CRUD normal pada AWS; konflik simultan HTTP 409 belum diuji live.

Implementasi saat pengujian CloudShell: commit `2af69ee` pada `feature/week14-final`. Lihat [As-built Architecture](architecture.md), [Testing Plan](testing-plan.md) dan [Evidence Index](../evidence/README.md).
