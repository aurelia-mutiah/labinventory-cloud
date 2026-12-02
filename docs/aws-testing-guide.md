# AWS Testing Guide — LabInventory

Track C — Serverless Architecture | Week 14

Status: planned; live Week 14 results have not yet been collected.

## 1. Purpose

Panduan operasional pengujian LabInventory pada AWS Academy Cloud Foundations Sandbox Lingkungan Hidup. Jalankan setelah deployment Week 14 selesai. Gunakan data sintetis dan jangan menampilkan credentials, session token, Authorization header, atau presigned URL pada bukti.

## 2. Prerequisites

- Ikuti [Deployment Plan](deployment-plan.md) untuk provisioning dan upload `labinventory-week14-deployment.zip`.
- Region target `us-east-1`, Lambda `labinventory-crud`, Python 3.11, x86_64, handler `src.lambda_function.lambda_handler`, memory 128 MB, timeout 15 detik.
- Execution role LabRole; Function URL AWS_IAM, BUFFERED.
- Bucket target `labinventory-534903-20261125`, object `inventory.json`. Gunakan nama aktual jika berbeda.
- Pastikan Block All Public Access aktif dan SSE-S3 tersedia. Jangan menimpa objek yang sudah berisi data. Inisialisasi `[]` hanya jika objek belum tersedia dan bucket memang milik project.
- Pastikan BUCKET_NAME dan OBJECT_KEY benar. Tunggu status update Lambda Successful.
- Pastikan akun penguji memiliki izin invoke Function URL dan invoke function sesuai kebijakan AWS yang berlaku. Jangan mengganti autentikasi menjadi NONE untuk mengatasi masalah izin.
- Pastikan branch pengembangan sudah dipush. Jika sudah digabung, gunakan branch final yang benar.

## 3. Initial connectivity

Pada Lambda Console, buat Test Event:

```json
{"httpMethod":"GET","path":"/barang"}
```

Expected: statusCode 200, data berupa array, total sesuai jumlah record. Inventaris kosong hanya diharapkan jika memang belum ada barang. Direct invocation ini bukan pengujian HTTP aktual.

Bukti usulan: `w14_08_initial_connectivity.png`.

## 4. Prepare CloudShell

Buka CloudShell pada region us-east-1. Gunakan credentials sesi bawaan, jangan menyalin access key ke file.

```bash
git clone --branch feature/week14-final https://github.com/aurelia-mutiah/labinventory-cloud.git labinventory-week14
cd labinventory-week14
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

Jika direktori sudah ada, periksa branch dan perubahan lokal sebelum melakukan pull. Jika branch sudah digabung, gunakan main yang berisi implementasi final. Jika venv atau instalasi dependency terhambat, catat kendala dan periksa SDK yang tersedia; jangan mengubah autentikasi endpoint.

Salin Function URL aktual dari Lambda Console, lalu jalankan:

```bash
export FUNCTION_URL='https://YOUR_FUNCTION_URL.lambda-url.us-east-1.on.aws/'
export AWS_REGION=us-east-1
```

Ganti placeholder sebelum melanjutkan. Jangan menambahkan path `/barang` pada base URL.

## 5. Automated live HTTP testing

```bash
set -o pipefail
python scripts/api_test.py --url "$FUNCTION_URL" --region "$AWS_REGION" | tee week14-http-results.txt
```

| ID | Scenario | Expected HTTP | Actual | Status |
|---|---|---:|---|---|
| HTTP-01 | Initial GET | 200 | — | NOT TESTED |
| HTTP-02 | POST create | 201 | — | NOT TESTED |
| HTTP-03 | GET verify created | 200 | — | NOT TESTED |
| HTTP-04 | PUT update | 200 | — | NOT TESTED |
| HTTP-05 | GET verify updated | 200 | — | NOT TESTED |
| HTTP-06 | POST negative quantity | 400 | — | NOT TESTED |
| HTTP-07 | DELETE nonexistent ID | 404 | — | NOT TESTED |
| HTTP-08 | DELETE test record | 200 | — | NOT TESTED |
| HTTP-09 | GET verify deletion | 200 | — | NOT TESTED |
| HTTP-10 | Unsigned GET | 403 | — | NOT TESTED |

Target: 10/10 PASS. Script menggunakan SigV4 dan melakukan cleanup record pengujian jika ID diketahui. Periksa record sisa jika request gagal atau response hilang; jangan menghapus record lain. Output dapat memuat data inventaris, sehingga hanya gunakan inventaris sintetis.

Bukti: screenshot response CRUD, negative tests, unsigned request, dan ringkasan hasil. Unduh file hasil yang sudah diperiksa sebelum mengakhiri lab.

## 6. Manual HTTP helper

Jalankan pada CloudShell dari root repository dengan venv aktif. Helper ini dibuat untuk pengujian manual terpisah; belum diuji pada AWS aktual.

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

## 7. Persistence after execution environment replacement

1. Pastikan tidak ada pengujian lain yang berjalan.
2. Buat record sintetis unik melalui HTTP:

```bash
python /tmp/labinventory_manual.py POST /barang '{"nama_barang":"Persistence-Test-Week14","kategori":"Peralatan Laboratorium","jumlah":3,"kondisi":"Baik"}'
```

3. Catat ID aktual dari response 201. Jalankan GET dan verifikasi ID beserta seluruh atribut. Periksa objek S3 tanpa mengubahnya. Catat log stream invocation sebelum perubahan.
4. Pada Lambda Console, Configuration > Environment variables > Edit, pertahankan semua variabel lama dan tambahkan `PERSISTENCE_TEST_MARKER` dengan nilai unik, misalnya `week14-check-1`. Simpan dan tunggu Last update status Successful. Ini merupakan perubahan konfigurasi yang dimaksudkan untuk mengganti execution environment; bukan tombol restart Lambda.
5. Jalankan kembali GET melalui helper. Verifikasi ID dan atribut identik. Periksa CloudWatch untuk log stream baru atau bukti cold start/initialization. Jangan menyatakan restart terbukti jika pergantian environment tidak dapat diverifikasi.
6. Hapus marker tambahan tanpa mengubah variabel lain, tunggu update selesai. Pertahankan record untuk skenario recovery berikutnya.

Expected: HTTP 200 dan record yang sama tetap tersedia pada S3 setelah perubahan konfigurasi. Pengujian ini tidak membuktikan persistensi setelah sandbox atau bucket dihapus.

Bukti usulan: `w14_persistence_before.png`, `w14_persistence_s3.png`, `w14_persistence_config_update.png`, `w14_persistence_after.png`, `w14_persistence_log_stream.png`.

Actual: — | Status: NOT TESTED.

## 8. Failure and recovery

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
| Normal | 200 | — | NOT TESTED |
| Failure | 500 | — | NOT TESTED |
| Recovery | 200, record unchanged | — | NOT TESTED |

Bukti usulan: `w14_failure_http500.png`, `w14_failure_cloudwatch.png`, `w14_recovery_http200.png`.

## 9. Security verification

- Lambda Function URL: AWS_IAM, HTTPS, BUFFERED; periksa konfigurasi akses.
- Unsigned request: HTTP 403, sebagaimana diuji pada HTTP-10.
- S3: Block All Public Access aktif, SSE-S3, tidak ada konfigurasi publik yang tidak diperlukan.
- Lambda: LabRole digunakan, akses S3 dan CloudWatch berfungsi. Role sandbox bukan bukti least privilege penuh.
- Tidak ada custom VPC atau security group yang dikelola project; jangan membuat security group hanya untuk bukti.
- Periksa repository dan riwayat commit terhadap pola credentials; pemeriksaan pola tidak menjamin semua rahasia terdeteksi.

Bukti: konfigurasi Function URL, hasil unsigned request, S3 permissions/encryption, execution role. Sensor informasi sensitif.

## 10. CloudWatch verification

Buka CloudWatch > Logs > Log groups > `/aws/lambda/labinventory-crud`. Pilih stream yang relevan dan cocokkan waktu/request ID dengan pengujian. Cari request method/path, response 200/201, warning 400/404, error 500, dan START/END/REPORT. HTTP 403 yang ditolak sebelum invocation tidak harus muncul pada log aplikasi. HTTP 409 telah diuji dengan simulasi lokal; jangan mengklaim konflik aktual tanpa pengujian aktual.

Bukti: screenshot log group, request sukses, negative test, failure dan recovery. Tunggu propagasi log jika belum terlihat.

## 11. Test data cleanup

Setelah persistence dan recovery selesai, hapus hanya ID record pengujian yang dibuat sendiri:

```bash
python /tmp/labinventory_manual.py DELETE /barang/REPLACE_WITH_ACTUAL_ID
python /tmp/labinventory_manual.py GET /barang
```

Ganti ID placeholder. Expected 200 dan ID pengujian tidak muncul kembali. Periksa S3; jangan memaksa isi menjadi `[]` jika terdapat record lain. Periksa BUCKET_NAME asli dan pastikan marker sementara sudah dihapus. Bersihkan helper sementara setelah bukti disimpan.

## 12. Troubleshooting

| Symptom | Check |
|---|---|
| Signed HTTP 403 | Credentials sesi, region, URL, izin invoke, waktu sistem, SigV4 |
| HTTP 500 | Environment variables, bucket/key, execution role, CloudWatch, deployment handler |
| HTTP 409 | Baca ulang data sebelum mencoba perubahan kembali |
| Import error | ZIP root, runtime, handler, dependency package |
| Missing logs | Region, execution role, log group, waktu propagasi |
| Expired session | Simpan bukti, catat BLOCKED, lanjutkan hanya pada sesi yang valid |

Jangan mengubah endpoint menjadi publik, menghapus data asli, atau menyembunyikan hasil gagal untuk memperoleh PASS.

## 13. Final result record

| Verification | Target | Actual | Status |
|---|---|---|---|
| Initial connectivity | 200 | — | NOT TESTED |
| Live HTTP suite | 10/10 | — | NOT TESTED |
| Persistence | Same ID and attributes | — | NOT TESTED |
| Failure/recovery | 200 → 500 → 200 | — | NOT TESTED |
| Security | Configuration verified | — | NOT TESTED |
| Monitoring | Relevant logs available | — | NOT TESTED |
| Test data cleanup | Test IDs absent | — | NOT TESTED |

Catat tanggal, region, nama resource aktual, commit yang dideploy, nama bukti, expected/actual result, dan kendala. PASS hanya setelah hasil aktual sesuai. Perbarui README, testing plan, evidence index, dan diagram as-built berdasarkan hasil aktual.

## 14. Before ending the lab

Rekam video demo 3–5 menit saat endpoint masih dapat diakses. Tampilkan live endpoint, CRUD, data tersimpan, resource AWS, bukti pengujian, dan trade-off arsitektur. Simpan dan periksa seluruh bukti serta video. Ikuti cleanup pada Deployment Plan dan ketentuan akses penilaian dosen; jangan menghapus resource sebelum demo dan bukti selesai. Akhiri sesi sandbox sesuai ketentuan dan catat status terminasi yang benar-benar terlihat.
