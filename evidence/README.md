# Evidence Documentation — LabInventory

## 1. Evidence Overview

Indeks bukti implementasi LabInventory pada AWS Academy Cloud Foundations Sandbox, region `us-east-1`. Inventaris lokal mencatat 82 screenshot (32 Week 12 dan 50 Week 14). File mentah disimpan di `evidence/raw/` dan tidak disertakan dalam repository publik. Ketersediaan file tidak berarti seluruh screenshot telah diaudit secara visual.

## 2. Week 12 — Baseline

Pengujian lokal 35/35 PASS, Lambda Test Event 9/9 PASS, dan signed HTTP GET 200. Seluruh CRUD Week 12 diuji melalui Test Event, bukan seluruhnya melalui HTTP langsung.

| ID | Filename | Description | Result / Status |
|---|---|---|---|
| EV-01 | 01_local_unit_testing.png | Hasil 20 unit tests lokal | Collected |
| EV-02 | 02_combined_testing.png | Hasil 35 automated tests | Collected |
| EV-03 | 03_sandbox_environment.png | Lingkungan AWS Academy Cloud Foundations Sandbox | Collected |
| EV-04 | 04_aws_console_region.png | AWS Management Console dan region us-east-1 | Collected |
| EV-05 | 05_s3_bucket_created.png | Bucket Amazon S3 berhasil dibuat | Collected |
| EV-06 | 06_s3_initial_data_uploaded.png | Objek inventory.json berhasil diunggah | Collected |
| EV-07 | aws_s3_final_inventory.png | Isi akhir inventory.json setelah pengujian | Collected |
| EV-08 | 07_lambda_function_created.png | Lambda function berhasil dibuat | Collected |
| EV-09 | 08_lambda_code_deployed.png | Source code berhasil di-deploy | Collected |
| EV-10 | aws_lambda_runtime_settings.png | Runtime Python dan konfigurasi handler | Collected |
| EV-11 | aws_lambda_environment_variables.png | Konfigurasi environment variables | Collected |
| EV-12 | aws_lambda_general_configuration.png | Konfigurasi memory dan timeout | Collected |
| EV-13 | aws_lambda_s3_permissions.png | Informasi izin akses Lambda terhadap Amazon S3 | Collected |
| EV-14 | aws_lambda_cloudwatch_permissions.png | Informasi izin pencatatan Amazon CloudWatch | Collected |
| EV-15 | aws_test_get_initial_inventory.png | GET initial inventory | PASS - 200 |
| EV-16 | aws_test_post_create_barang.png | POST create barang | PASS - 201 |
| EV-17 | aws_test_get_read_barang.png | GET read barang | PASS - 200 |
| EV-18 | aws_test_put_update_barang.png | PUT update barang | PASS - 200 |
| EV-19 | aws_test_get_verify_update.png | GET verify updated data | PASS - 200 |
| EV-20 | aws_test_delete_barang.png | DELETE barang | PASS - 200 |
| EV-21 | aws_test_get_final_verification.png | GET verification after delete | PASS - 200 |
| EV-22 | aws_test_post_invalid_jumlah.png | Validasi jumlah negatif | PASS - 400 |
| EV-23 | aws_test_delete_not_found.png | Penanganan ID barang tidak ditemukan | PASS - 404 |
| EV-24 | aws_cloudwatch_log_group.png | Log group Lambda tersedia | Collected |
| EV-25 | aws_cloudwatch_log_events.png | Informasi request dan log eksekusi Lambda | Collected |
| EV-26 | aws_lambda_function_url.png | Konfigurasi Lambda Function URL dengan AWS_IAM | Collected |
| EV-27 | aws_http_connectivity_test.png | Pengujian HTTPS melalui AWS CloudShell | Collected |
| EV-28 | aws_s3_block_public_access.png | Block All Public Access aktif | Collected |
| EV-29 | aws_s3_default_encryption.png | Default encryption menggunakan SSE-S3 | Collected |
| EV-30 | final_github_repository.png | Tampilan repository GitHub final | Collected |
| EV-31 | final_git_commit_history.png | Riwayat commit pengembangan | Collected |
| EV-32 | final_architecture_diagram.png | Diagram arsitektur final | Collected |

## 3. Week 14 — Evidence Index

Deployment aktual: 2 Desember 2026, source commit `2af69ee`. Nomor screenshot 01 dan 21 tidak digunakan.

### 3.1 Local testing and package

| Filename | Description | Status |
|---|---|---|
| w14_02_final_automated_testing.png | 60 automated tests passed | Collected |
| w14_03_complete_regression_testing.png | 75 regression tests passed | Collected |
| w14_04_final_regression_testing.png | 78 regression tests passed | Collected |
| w14_05_deployment_sdk_testing.png | 78 tests dengan dependency deployment | Collected |
| w14_06_deployment_zip_validation.png | Validasi integritas dan isi ZIP | Collected |
| w14_07_deployment_handler_validation.png | Validasi import handler secara terisolasi | Collected |

### 3.2 AWS environment and deployment

| Filename | Description | Status |
|---|---|---|
| w14_08_sandbox_environment.png | Sesi sandbox aktif | Collected |
| w14_09_aws_console_region.png | Region us-east-1 | Collected |
| w14_10_s3_bucket_created.png | Bucket S3 dibuat | Collected |
| w14_11_s3_initial_data_uploaded.png | Objek inventory.json awal | Collected |
| w14_12_s3_block_public_access.png | Block Public Access | Collected |
| w14_13_s3_default_encryption.png | SSE-S3 | Collected |
| w14_14_lambda_function_created.png | Lambda dibuat | Collected |
| w14_15_lambda_code_deployed.png | Package Week 14 diunggah | Collected |
| w14_16_lambda_runtime_settings.png | Python 3.11 dan handler | Collected |
| w14_17_lambda_general_configuration.png | Memory 128 MB dan timeout 15 detik | Collected |
| w14_18_lambda_environment_variables.png | BUCKET_NAME dan OBJECT_KEY | Collected |
| w14_19_lambda_s3_permissions.png | Izin S3 LabRole | Collected |
| w14_20_lambda_cloudwatch_permissions.png | Izin CloudWatch LabRole | Collected |

### 3.3 Connectivity and live HTTP

| Filename | Description | Status |
|---|---|---|
| w14_22_lambda_initial_test.png | Direct invocation statusCode 200 | Collected |
| w14_23_http_connectivity_test.png | Signed GET HTTP 200 | Collected |
| w14_24_http_api_test_summary.png | Live HTTP suite 10/10 PASS | Collected |

### 3.4 Persistence

| Filename | Description | Status |
|---|---|---|
| w14_25_persistence_create_barang.png | POST 201 Digital Oscilloscope | Collected |
| w14_26_persistence_before_restart.png | GET sebelum perubahan memory | Collected |
| w14_27_persistence_s3_before_restart.png | Record tersimpan di S3 | Collected |
| w14_28_persistence_lambda_configuration_updated.png | Memory 256 MB | Collected |
| w14_29_persistence_after_restart.png | GET 200 dengan record identik | Collected |
| w14_30_persistence_cloudwatch_verification.png | Log stream baru dan INIT_START | Collected |
| w14_31_persistence_configuration_restored.png | Memory kembali 128 MB | Collected |

### 3.5 Failure and recovery

| Filename | Description | Status |
|---|---|---|
| w14_32_failure_baseline_success.png | GET normal 200 | Collected |
| w14_33_failure_invalid_bucket_configuration.png | BUCKET_NAME sementara tidak tersedia | Collected |
| w14_34_failure_http_500.png | HTTP 500 generik | Collected |
| w14_35_failure_cloudwatch_logs.png | NoSuchBucket dan response 500 | Collected |
| w14_36_recovery_http_200.png | GET 200 setelah pemulihan | Collected |
| w14_37_recovery_s3_data.png | Record asli tetap tersedia | Collected |

### 3.6 Security, monitoring and regression

| Filename | Description | Status |
|---|---|---|
| w14_38_security_s3_public_access.png | Empat pengaturan Block Public Access true | Collected |
| w14_39_security_s3_encryption.png | SSE-S3 AES256 | Collected |
| w14_40_security_function_url.png | AWS_IAM dan BUFFERED | Collected |
| w14_41_security_iam_role.png | LabRole dan konfigurasi Lambda | Collected |
| w14_42_cloudwatch_log_group.png | Log group aplikasi | Collected |
| w14_43_cloudwatch_recovery_logs.png | Log response sukses setelah recovery | Collected |
| w14_44_final_http_regression.png | HTTP suite ulang 10/10 PASS | Collected |
| w14_45_final_s3_verification.png | Record persistensi tetap tersedia | Collected |

### 3.7 Cleanup and End Lab

| Filename | Description | Status |
|---|---|---|
| w14_before_cleanup.png | Data sebelum cleanup | Collected |
| w14_cleanup_test_record.png | DELETE record uji HTTP 200 | Collected |
| w14_end_lab.png | Pesan terminasi resource dimulai | Collected |
| w14_final_api_verification.png | GET 200 total 0 | Collected |
| w14_final_configuration_verification.png | Konfigurasi asli dan status Successful | Collected |
| w14_final_empty_inventory.png | Isi S3 [] | Collected |

### 3.8 As-built architecture

| Filename | Description | Status |
|---|---|---|
| w14_final_architecture_diagram.png | Diagram aktual AWS 2 Desember 2026 | Collected |

## 4. Verification Summary

| Verification | Result |
|---|---|
| Automated local tests | 78/78 PASS |
| Live HTTP suite and final regression | 10/10 PASS masing-masing |
| Persistence | Record identik setelah memory 128 → 256 → 128 MB dan execution environment baru |
| Failure and recovery | GET 200 → 500 → 200; NoSuchBucket tercatat; data tetap utuh |
| Security and monitoring | AWS_IAM, unsigned 403, Block Public Access, SSE-S3, LabRole dan CloudWatch terverifikasi |
| Test data cleanup | DELETE 200, GET total 0, S3 `[]` |
| End Lab | Terminasi dimulai; penyelesaian tidak diverifikasi |

Konflik conditional write HTTP 409 diuji melalui simulasi lokal, bukan concurrent write aktual. LabRole merupakan role bawaan sandbox, bukan custom least-privilege policy. Persistensi tidak diuji setelah terminasi sandbox.

## 5. Evidence Security

Folder `evidence/raw/` dan `evidence/private/` dikecualikan melalui `.gitignore`. Bukti dibagikan secara terpisah dalam salinan yang telah diperiksa; kredensial, token, private key dan presigned URL tidak boleh disertakan. Penyensoran tidak mengubah hasil pengujian.

## 6. Related Documentation

- [Project README](../README.md)
- [Architecture Documentation](../docs/architecture.md)
- [Design Brief](../docs/design-brief.md)
- [Deployment and Cleanup](../docs/deployment-plan.md)
- [Testing Plan](../docs/testing-plan.md)
- [As-built diagram](../docs/architecture.png)
