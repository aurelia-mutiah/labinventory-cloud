# LabInventory — Testing Plan and Results

Week 14 | Track C — Serverless

Pengujian AWS aktual dilakukan pada 2 Desember 2026, region us-east-1, dengan source branch `feature/week14-final` (commit CloudShell `2af69ee`). Sesi sandbox telah diakhiri. Prosedur berikut dapat digunakan untuk replikasi pada sesi aktif, bukan bukti endpoint masih tersedia.

## 1. Scope and historical baseline

Pengujian mencakup CRUD, validasi input, penyimpanan S3, autentikasi HTTP, persistensi, recovery, dan observability. Week 12 menghasilkan 35/35 automated tests, 9/9 direct Lambda Test Events, dan signed GET HTTP 200. POST, PUT, DELETE Week 12 bukan pengujian HTTP langsung. Detail historis tersedia pada riwayat Git dan [Evidence Index](../evidence/README.md).

## 2. Automated tests and package validation

### 2.1 Regression Testing

| Test Suite | File | Total | Passed | Failed |
|---|---|---:|---:|---:|
| Inventory and Storage | tests/test_inventory.py | 30 | 30 | 0 |
| Simulated AWS Integration | tests/test_aws_integration.py | 30 | 30 | 0 |
| HTTP API Script | tests/test_api_script.py | 18 | 18 | 0 |
| Total | | 78 | 78 | 0 |

```bash
python -m unittest discover -s tests -v
python -m pip check
```

Status: PASS (78/78). Pengujian lokal tidak menggunakan resource AWS aktual.

Cakupan tambahan: validasi ID dan atribut data tersimpan, penolakan data rusak tanpa menimpa penyimpanan, pemulihan setelah data diperbaiki, S3 ETag, IfMatch, IfNoneMatch, konflik 409/412 dari S3 yang dipetakan menjadi HTTP 409, pemulihan setelah konflik, logging status response, dan signing request HTTP termasuk SHA-256 payload.

### 2.2 Deployment Package Validation

| Pemeriksaan | Hasil |
|---|---|
| Package | labinventory-week14-deployment.zip |
| Boto3 / Botocore | 1.44.11 / 1.44.16 |
| Regression testing dengan SDK package | 78/78 PASS |
| ZIP integrity dan required files | PASS |
| Source consistency | PASS |
| CA certificate dan forbidden filename check | PASS |
| Lambda package size limits | PASS |
| Isolated handler import | PASS |

Validasi import tidak membuktikan bahwa handler telah berjalan pada AWS. Pemeriksaan nama file bukan audit rahasia yang menyeluruh.

## 3. Prerequisites

- Ikuti [Deployment Plan](deployment-plan.md) untuk provisioning dan upload `labinventory-week14-deployment.zip`.
- Region aktual `us-east-1`, Lambda `labinventory-crud`, Python 3.11, x86_64, handler `src.lambda_function.lambda_handler`, memory 128 MB, timeout 15 detik.
- Execution role LabRole; Function URL AWS_IAM, BUFFERED.
- Bucket aktual `labinventory-534903-20261125`, object `inventory.json`. Gunakan nama aktual jika berbeda.
- Pastikan Block All Public Access aktif dan SSE-S3 tersedia. Jangan menimpa objek yang sudah berisi data. Inisialisasi `[]` hanya jika objek belum tersedia dan bucket memang milik project.
- Pastikan BUCKET_NAME dan OBJECT_KEY benar. Tunggu status update Lambda Successful.
- Pastikan akun penguji memiliki izin invoke Function URL dan invoke function sesuai kebijakan AWS yang berlaku. Jangan mengganti autentikasi menjadi NONE untuk mengatasi masalah izin.
- Gunakan source code yang sesuai dengan package deployment.

## 4. Initial connectivity

Pada Lambda Console, buat Test Event:

```json
{"httpMethod":"GET","path":"/barang"}
```

Expected: statusCode 200, data berupa array, total sesuai jumlah record. Inventaris kosong hanya diharapkan jika memang belum ada barang. Direct invocation ini bukan pengujian HTTP aktual.

Actual: direct invocation statusCode 200, total 0, data []. PASS. Signed HTTP GET terpisah juga menghasilkan HTTP 200. Bukti: `w14_22_lambda_initial_test.png`, `w14_23_http_connectivity_test.png`.

## 5. Prepare CloudShell

Buka CloudShell pada region us-east-1. Gunakan credentials sesi bawaan, jangan menyalin access key ke file.

```bash
git clone https://github.com/aurelia-mutiah/labinventory-cloud.git labinventory-week14
cd labinventory-week14
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

Jika direktori sudah ada, periksa branch dan perubahan lokal sebelum melakukan pull. Gunakan commit yang sesuai dengan deployment yang diuji. Jika venv atau instalasi dependency terhambat, catat kendala dan periksa SDK yang tersedia; jangan mengubah autentikasi endpoint.

Salin Function URL aktual dari Lambda Console, lalu jalankan:

```bash
export FUNCTION_URL='https://YOUR_FUNCTION_URL.lambda-url.us-east-1.on.aws/'
export AWS_REGION=us-east-1
```

Ganti placeholder sebelum melanjutkan. Jangan menambahkan path `/barang` pada base URL.

## 6. Automated live HTTP testing

```bash
set -o pipefail
python scripts/api_test.py --url "$FUNCTION_URL" --region "$AWS_REGION" | tee week14-http-results.txt
```

| ID | Scenario | Expected HTTP | Actual | Status |
|---|---|---:|---|---|
| HTTP-01 | Initial GET | 200 | 200 | PASS |
| HTTP-02 | POST create | 201 | 201 | PASS |
| HTTP-03 | GET verify created | 200 | 200 | PASS |
| HTTP-04 | PUT update | 200 | 200 | PASS |
| HTTP-05 | GET verify updated | 200 | 200 | PASS |
| HTTP-06 | POST negative quantity | 400 | 400 | PASS |
| HTTP-07 | DELETE nonexistent ID | 404 | 404 | PASS |
| HTTP-08 | DELETE test record | 200 | 200 | PASS |
| HTTP-09 | GET verify deletion | 200 | 200 | PASS |
| HTTP-10 | Unsigned GET | 403 | 403 | PASS |

Actual: 10/10 PASS pada pengujian awal dan 10/10 PASS pada final regression. Bukti: `w14_24_http_api_test_summary.png`, `w14_44_final_http_regression.png`. Perintah dengan tee di atas adalah contoh replikasi; keberadaan file output teks tidak dikonfirmasi. Script menggunakan SigV4 dan melakukan cleanup record pengujian jika ID diketahui. Periksa record sisa jika request gagal atau response hilang; jangan menghapus record lain. Output dapat memuat data inventaris, sehingga hanya gunakan inventaris sintetis.

Bukti pengujian dicatat dalam Evidence Index.

## 7. Manual HTTP helper

Jalankan pada CloudShell dari root repository dengan venv aktif. Helper berikut adalah contoh replikasi. Pengujian manual aktual menggunakan APIClient melalui Python di CloudShell; file helper ini sendiri tidak dikonfirmasi pernah dijalankan.

```bash
cat > /tmp/labinventory_manual.py <<'PY'
import json
import os
import sys
from scripts.api_test import APIClient

client = APIClient(os.environ['FUNCTION_URL'], os.environ.get('AWS_REGION', 'us-east-1'))
method, path = sys.argv[1:3]
payload = json.loads(sys.argv[3]) if len(sys.argv) > 3 else None
status, body = client.request(method, path, payload=payload)
print('HTTP Status:', status)
print(json.dumps(body, indent=2, ensure_ascii=False))
PY
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
python /tmp/labinventory_manual.py GET /barang
```

Jika interface APIClient berbeda pada branch aktual, periksa `scripts/api_test.py` dan sesuaikan helper sebelum melanjutkan. Jangan mencetak signed headers.

## 8. Persistence after execution environment replacement

1. Pastikan tidak ada pengujian lain yang berjalan.
2. Buat record sintetis unik melalui HTTP:

```bash
python /tmp/labinventory_manual.py POST /barang '{"nama_barang":"Digital Oscilloscope","kategori":"Peralatan Elektronika","jumlah":5,"kondisi":"Baik"}'
```

3. Catat ID aktual dari response 201. Jalankan GET dan verifikasi ID beserta seluruh atribut. Periksa objek S3 tanpa mengubahnya. Catat log stream invocation sebelum perubahan.
4. Pada Lambda Console, Configuration > General configuration > Edit, ubah memory dari 128 MB menjadi 256 MB tanpa mengubah konfigurasi penyimpanan. Simpan dan tunggu Last update status Successful. Ini merupakan perubahan konfigurasi yang dimaksudkan untuk mengganti execution environment; bukan tombol restart Lambda.
5. Jalankan kembali GET melalui helper. Verifikasi ID dan atribut identik. Periksa CloudWatch untuk log stream baru atau bukti cold start/initialization. Jangan menyatakan restart terbukti jika pergantian environment tidak dapat diverifikasi.
6. Kembalikan memory ke 128 MB tanpa mengubah konfigurasi lain, tunggu update selesai dan verifikasi GET kembali. Pertahankan record untuk skenario recovery berikutnya.

Expected: HTTP 200 dan record yang sama tetap tersedia pada S3 setelah perubahan konfigurasi. Pengujian ini tidak membuktikan persistensi setelah sandbox atau bucket dihapus.

Bukti: `w14_25_persistence_create_barang.png`, `w14_26_persistence_before_restart.png`, `w14_27_persistence_s3_before_restart.png`, `w14_28_persistence_lambda_configuration_updated.png`, `w14_29_persistence_after_restart.png`, `w14_30_persistence_cloudwatch_verification.png`, `w14_31_persistence_configuration_restored.png`.

Actual: POST 201 menghasilkan BRG-FE9FE2EFC83E (Digital Oscilloscope, Peralatan Elektronika, jumlah 5, Baik). GET 200 sebelum dan sesudah perubahan mengembalikan record yang sama. CloudWatch menunjukkan log stream berbeda dan INIT_START setelah perubahan memory ke 256 MB. Memory dikembalikan ke 128 MB dan GET tetap berhasil. Status: PASS.

## 9. Failure and recovery

Gunakan record persistensi yang sama agar dapat memeriksa integritas data.

1. Jalankan GET normal; target HTTP 200. Catat BUCKET_NAME asli secara tepat.
2. Ubah hanya BUCKET_NAME pada environment variables Lambda ke nama bucket uji yang valid secara sintaks tetapi dipastikan tidak tersedia untuk project. Jangan membuat bucket tersebut, jangan menghapus bucket asli, dan jangan mengirim operasi tulis saat konfigurasi salah.
3. Tunggu update Successful, lalu jalankan:

```bash
python /tmp/labinventory_manual.py GET /barang
```

4. Expected HTTP 500 dengan pesan generik kesalahan penyimpanan. Periksa CloudWatch untuk storage error dan response 500.
5. Segera kembalikan BUCKET_NAME asli, termasuk jika hasil berbeda dari expected. Tunggu update Successful.
6. Jalankan GET kembali. Expected HTTP 200 dan record persistensi masih identik. Periksa CloudWatch dan objek S3 asli.

| Phase | Expected | Actual | Status |
|---|---|---|---|
| Normal | 200 | 200 | PASS |
| Failure | 500 | 500 | PASS |
| Recovery | 200, record unchanged | 200, record identik | PASS |

Actual: BUCKET_NAME sementara diubah menjadi `labinventory-534903-failure-test-invalid`. GET menghasilkan HTTP 500 dengan pesan generik; CloudWatch mencatat NoSuchBucket dan StorageError. Setelah bucket asli dipulihkan, GET 200 dan data S3 tetap sama.

Bukti: `w14_32_failure_baseline_success.png`, `w14_33_failure_invalid_bucket_configuration.png`, `w14_34_failure_http_500.png`, `w14_35_failure_cloudwatch_logs.png`, `w14_36_recovery_http_200.png`, `w14_37_recovery_s3_data.png`.

## 10. Security verification

- Lambda Function URL: AWS_IAM, HTTPS, BUFFERED; periksa konfigurasi akses.
- Unsigned request: HTTP 403, sebagaimana diuji pada HTTP-10.
- S3: Block All Public Access aktif, SSE-S3, tidak ada konfigurasi publik yang tidak diperlukan.
- Lambda: LabRole digunakan, akses S3 dan CloudWatch berfungsi. Role sandbox bukan bukti least privilege penuh.
- Tidak ada custom VPC atau security group yang dikelola project; jangan membuat security group hanya untuk bukti.
- Periksa repository dan riwayat commit terhadap pola credentials; pemeriksaan pola tidak menjamin semua rahasia terdeteksi.

Actual: AWS_IAM dan BUFFERED terverifikasi, unsigned GET 403, keempat pengaturan Block Public Access bernilai true, SSE-S3 (AES256), LabRole digunakan dan akses S3 serta logs berhasil. Audit credentials repository merupakan pemeriksaan terpisah; hasil pengujian AWS tidak membuktikan ketiadaan secrets dalam Git.

Bukti: `w14_38_security_s3_public_access.png`, `w14_39_security_s3_encryption.png`, `w14_40_security_function_url.png`, `w14_41_security_iam_role.png`, `w14_24_http_api_test_summary.png`. Sensor informasi sensitif.

## 11. CloudWatch verification

Buka CloudWatch > Logs > Log groups > `/aws/lambda/labinventory-crud`. Pilih stream yang relevan dan cocokkan waktu/request ID dengan pengujian. Cari request method/path, response 200/201, warning 400/404, error 500, dan START/END/REPORT. HTTP 403 yang ditolak sebelum invocation tidak harus muncul pada log aplikasi. HTTP 409 telah diuji dengan simulasi lokal; jangan mengklaim konflik aktual tanpa pengujian aktual.

Actual: log group tersedia, request GET dan response 200 tercatat, log stream baru dan INIT_START teramati, serta error 500 dan response 200 setelah pemulihan terverifikasi.

Bukti: `w14_42_cloudwatch_log_group.png`, `w14_43_cloudwatch_recovery_logs.png`, `w14_30_persistence_cloudwatch_verification.png`, `w14_35_failure_cloudwatch_logs.png`.

## 12. Test data cleanup

Setelah persistence dan recovery selesai, hapus hanya ID record pengujian yang dibuat sendiri:

```bash
python /tmp/labinventory_manual.py DELETE /barang/REPLACE_WITH_ACTUAL_ID
python /tmp/labinventory_manual.py GET /barang
```

Ganti ID placeholder. Expected 200 dan ID pengujian tidak muncul kembali. Periksa S3; jangan memaksa isi menjadi `[]` jika terdapat record lain. Periksa BUCKET_NAME asli dan pastikan memory kembali ke 128 MB. Bersihkan helper sementara jika dibuat.

Actual: DELETE BRG-FE9FE2EFC83E menghasilkan HTTP 200; GET akhir HTTP 200, total 0, data []; S3 berisi []. Konfigurasi asli terverifikasi. PASS. Bukti: `w14_cleanup_test_record.png`, `w14_final_empty_inventory.png`, `w14_final_api_verification.png`, `w14_final_configuration_verification.png`.

## 13. Summary and limitations

| Verification | Actual result |
|---|---|
| Local automated tests | 78/78 PASS |
| Deployment package validation | PASS |
| Direct Lambda connectivity | statusCode 200 |
| Live HTTP API | 10/10 PASS, repeated twice |
| Persistence | PASS — identical record across execution environments |
| Failure/recovery | PASS — 200 → 500 → 200 |
| Security and monitoring | PASS for executed AWS checks |
| Test data cleanup | PASS — final GET 200, total 0; S3 [] |
| Final repository secret review | NOT TESTED in this test record |

Conditional writes (ETag, IfMatch, IfNoneMatch) and conflict handling HTTP 409 were tested locally using simulated AWS integration. Normal writes succeeded on AWS; live concurrent conflict testing was not performed. Load testing, performance benchmarking, penetration testing and full least-privilege audit were not performed. LabRole is sandbox-provided and broad. Frontend testing is not applicable. Repeated runs do not increase the number of unique scenarios.

PASS means actual results match expected results; FAIL means mismatch; NOT TESTED means not executed; BLOCKED means execution prevented; NOT APPLICABLE means outside scope. Expected negative responses such as 400, 403, 404 and controlled 500 are successful tests when the expected behavior is observed.

## 14. Evidence and resource lifecycle

See [Evidence Index](../evidence/README.md) for screenshot filenames and [Deployment Plan](deployment-plan.md) for deployment, troubleshooting and resource cleanup. Raw screenshots are excluded from Git. Redact credentials, tokens, authorization headers and presigned URLs before sharing.

End Lab initiated resource termination after test data cleanup. Manual resource deletion was not performed; completion of termination was not verified. No claim is made that the old endpoint remains accessible.
