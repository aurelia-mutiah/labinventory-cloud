
# Architecture Design — LabInventory

## 1. Architecture Overview

LabInventory merupakan prototipe sistem inventaris barang
laboratorium berbasis cloud yang menggunakan pendekatan
Track C — Serverless Architecture pada Amazon Web Services
(AWS).

Arsitektur memisahkan antarmuka akses, logika aplikasi,
penyimpanan data, pengaturan izin akses, dan pencatatan
aktivitas sistem.

Implementasi Week 12 dilakukan menggunakan AWS Academy Cloud
Foundations Sandbox Lingkungan Hidup pada region US East
(N. Virginia), us-east-1.

Arsitektur tersebut dipertahankan sebagai target implementasi
Week 14 dengan peningkatan reliability, data consistency,
application logging, dan automated HTTP API testing.

Sistem menyediakan empat operasi utama, yaitu Create,
Read, Update, dan Delete (CRUD) terhadap entitas Barang.

## 2. Architecture Diagram

### 2.1 Week 14 Target Architecture

```mermaid
flowchart TD
    Client["Authorized Client / AWS CloudShell<br/>Automated HTTP API Testing"]
    Tester["AWS Lambda Console<br/>Test Event"]

    subgraph AWS["AWS Cloud - us-east-1"]
        URL["Lambda Function URL<br/>AWS_IAM Authentication"]
        Lambda["AWS Lambda<br/>labinventory-crud<br/>Python 3.11<br/>CRUD and Validation"]
        S3["Amazon S3 - Private Bucket<br/>inventory.json<br/>Block Public Access and SSE-S3"]
        IAM["AWS IAM<br/>LabRole"]
        CW["Amazon CloudWatch<br/>Application and Execution Logs"]

        URL <-->|Request / Response| Lambda
        Lambda <-->|GetObject and ETag / Conditional PutObject| S3
        IAM -.->|Execution Permissions| Lambda
        Lambda -->|Request, Response, Conflict and Error Logs| CW
    end

    Client <-->|HTTPS / AWS Signature V4| URL
    Tester <-->|Direct Invocation| Lambda

    style Client fill:#475569,color:#ffffff
    style Tester fill:#475569,color:#ffffff
    style URL fill:#7055B5,color:#ffffff
    style Lambda fill:#FF9900,color:#242424
    style S3 fill:#569A31,color:#ffffff
    style IAM fill:#DD344C,color:#ffffff
    style CW fill:#C925D1,color:#ffffff
```

Diagram menunjukkan dua mekanisme akses terhadap aplikasi:

- HTTPS melalui Lambda Function URL dengan autentikasi AWS IAM.
- Direct invocation melalui Lambda Console Test Event.

AWS Lambda berperan sebagai komponen utama yang menjalankan
logika aplikasi, mengakses Amazon S3, dan menghasilkan
application logs melalui Amazon CloudWatch.

Peningkatan Week 14 mencakup conditional writes menggunakan
S3 ETag, validasi data tersimpan, dan pencatatan HTTP
response status.

Diagram merupakan pengembangan arsitektur Week 12 dan
masih berstatus target architecture sampai deployment
Week 14 berhasil diverifikasi.

### 2.2 Application Component Architecture

```mermaid
flowchart TD
    Request["HTTP Request / Lambda Event"]
    Handler["lambda_function.py<br/>Routing, Response and Logging"]
    Service["inventory.py<br/>InventoryService"]
    Storage["s3_storage.py<br/>S3Storage"]
    Local["storage.py<br/>JsonStorage"]
    S3["Amazon S3<br/>inventory.json"]
    JSON["Local JSON File"]
    Tests["Local Automated Tests"]

    Request --> Handler
    Handler --> Service
    Service --> Storage
    Storage <--> S3
    Tests --> Service
    Service -.->|Local Testing| Local
    Local <--> JSON
```

Pada deployment AWS, InventoryService menggunakan
S3Storage sebagai adapter penyimpanan.

JsonStorage digunakan untuk pengembangan dan pengujian
lokal. Penyimpanan lokal bukan bagian dari persistent
storage pada deployment AWS Lambda.

## 3. AWS Service Responsibilities

| Service | Responsibility |
|---|---|
| Lambda Function URL | Menyediakan antarmuka HTTPS terautentikasi |
| AWS Lambda | Menjalankan logika CRUD, routing, validasi, dan error handling |
| Amazon S3 | Menyimpan data inventaris secara persisten dalam format JSON |
| AWS IAM | Mengatur autentikasi, otorisasi, dan izin akses layanan |
| Amazon CloudWatch | Menyimpan application logs dan informasi eksekusi Lambda |
| AWS CloudShell | Lingkungan pengujian HTTP API menggunakan kredensial sesi AWS |

## 4. Infrastructure Configuration

Konfigurasi berikut mengacu pada implementasi Week 12
dan menjadi target deployment Week 14.

Seluruh resource dan konfigurasi aktual perlu diperiksa
kembali setelah AWS Academy Sandbox diaktifkan.

### 4.1 AWS Environment

| Configuration | Target Value |
|---|---|
| Environment | AWS Academy Cloud Foundations Sandbox Lingkungan Hidup |
| Region | US East (N. Virginia) |
| Region code | us-east-1 |
| Architecture track | Track C — Serverless |

### 4.2 AWS Lambda

| Configuration | Target Value |
|---|---|
| Function name | labinventory-crud |
| Runtime | Python 3.11 |
| Architecture | x86_64 |
| Memory | 128 MB |
| Timeout | 15 seconds |
| Ephemeral storage | 512 MB |
| Handler | src.lambda_function.lambda_handler |
| Execution role | LabRole |
| Deployment method | ZIP package |
| Deployment filename | labinventory-week14-deployment.zip |

Deployment package Week 14 mencakup source code
aplikasi dan dependency Python.

Package telah divalidasi menggunakan boto3 1.44.11
dan botocore 1.44.16.

### 4.3 Amazon S3

| Configuration | Target Value |
|---|---|
| Bucket name | labinventory-534903-20261125 |
| Region | us-east-1 |
| Object key | inventory.json |
| Data format | JSON |
| Storage class | Standard |
| Public access | Blocked |
| Default encryption | SSE-S3 |
| Data consistency | ETag and conditional writes |

Nama bucket mengacu pada implementasi Week 12.

Apabila bucket tersebut tidak tersedia pada sesi
Week 14, nama bucket aktual perlu disesuaikan
pada environment variables dan dokumentasi final.

### 4.4 Lambda Environment Variables

| Key | Target Value |
|---|---|
| BUCKET_NAME | labinventory-534903-20261125 |
| OBJECT_KEY | inventory.json |

Environment variables digunakan untuk memisahkan
konfigurasi penyimpanan dari source code aplikasi.

Kredensial AWS tidak dimasukkan secara manual ke
dalam environment variables aplikasi.

### 4.5 Lambda Function URL

| Configuration | Target Value |
|---|---|
| Authentication type | AWS_IAM |
| Invoke mode | BUFFERED |
| Protocol | HTTPS |
| CORS | Not enabled |
| Request authentication | AWS Signature Version 4 |

Function URL menyediakan akses HTTPS langsung terhadap
Lambda tanpa memerlukan Amazon API Gateway.

Alamat Function URL aktual tidak dicantumkan pada
repository publik.

Ketersediaan endpoint bergantung pada resource dan
masa aktif AWS Academy Sandbox.

### 4.6 Amazon CloudWatch

| Configuration | Target Value |
|---|---|
| Log group | /aws/lambda/labinventory-crud |
| Log class | Standard |
| Log source | AWS Lambda |
| Retention | Verify during deployment |

Pada Week 12, retention log group menggunakan
konfigurasi Never expire.

Konfigurasi retention aktual perlu diperiksa kembali
pada deployment Week 14.

CloudWatch digunakan untuk memantau request, response
status, storage conflicts, application errors, durasi
eksekusi, dan penggunaan memori.

## 5. Request Flow

### 5.1 HTTP Request Flow

1. Client menyiapkan HTTP method, path, dan request body.
2. Request ditandatangani menggunakan AWS Signature Version 4.
3. Client mengirimkan request melalui Lambda Function URL.
4. AWS melakukan autentikasi dan otorisasi berdasarkan IAM.
5. Lambda menerima request dalam format HTTP event.
6. Lambda menentukan operasi berdasarkan HTTP method dan path.
7. InventoryService menjalankan logika bisnis dan validasi data.
8. S3Storage membaca atau memperbarui inventory.json melalui boto3.
9. Operasi perubahan data menggunakan conditional writes.
10. Lambda menghasilkan response dalam format JSON.
11. Function URL meneruskan HTTP response kepada client.
12. Aktivitas dan hasil eksekusi dicatat melalui CloudWatch.

Request yang tidak memenuhi autentikasi atau izin AWS
dapat ditolak sebelum mencapai Lambda handler.

### 5.2 Direct Invocation Flow

1. Tester membuka AWS Lambda Console.
2. Tester menjalankan Lambda Test Event.
3. Lambda menerima event yang merepresentasikan HTTP request.
4. Lambda menjalankan operasi CRUD sesuai event.
5. Lambda mengakses data inventaris pada Amazon S3.
6. Hasil eksekusi ditampilkan pada Lambda Console.
7. Log eksekusi dicatat melalui CloudWatch.

Direct invocation tidak melewati Lambda Function URL.

Oleh karena itu, keberhasilan Lambda Test Event tidak
secara langsung membuktikan keberhasilan autentikasi
dan konektivitas HTTP melalui Function URL.

## 6. Data Flow

### 6.1 Create — POST /barang

- Menerima data barang baru.
- Memvalidasi atribut barang.
- Membaca daftar inventaris dan ETag dari Amazon S3.
- Memvalidasi struktur data inventaris yang tersimpan.
- Membuat ID barang secara otomatis.
- Menambahkan barang ke dalam daftar inventaris.
- Menyimpan kembali inventory.json menggunakan conditional PutObject.
- Mengembalikan status 201 Created apabila berhasil.

### 6.2 Read — GET /barang

- Membaca inventory.json menggunakan GetObject.
- Memvalidasi struktur data inventaris.
- Mengambil daftar barang dan jumlah data inventaris.
- Mengembalikan data dalam format JSON.
- Mengembalikan status 200 OK apabila berhasil.

### 6.3 Update — PUT /barang/{id_barang}

- Menerima ID barang dan data pembaruan.
- Memvalidasi atribut data pembaruan.
- Membaca daftar inventaris dan ETag dari Amazon S3.
- Memvalidasi struktur data yang tersimpan.
- Mencari barang berdasarkan ID.
- Memperbarui atribut barang dengan mempertahankan ID.
- Menyimpan kembali inventory.json menggunakan conditional PutObject.
- Mengembalikan status 200 OK apabila berhasil.

### 6.4 Delete — DELETE /barang/{id_barang}

- Menerima ID barang yang akan dihapus.
- Membaca daftar inventaris dan ETag dari Amazon S3.
- Memvalidasi struktur data yang tersimpan.
- Mencari barang berdasarkan ID.
- Menghapus barang dari daftar inventaris.
- Menyimpan kembali inventory.json menggunakan conditional PutObject.
- Mengembalikan status 200 OK apabila berhasil.

Operasi Delete menghapus entitas barang dari isi file JSON,
bukan menghapus objek inventory.json dari bucket S3.

### 6.5 Data Consistency

Implementasi Week 14 menggunakan optimistic concurrency
control melalui S3 ETag dan conditional writes.

```mermaid
flowchart TD
    Start["Create / Update / Delete"]
    Read["GetObject and Read ETag"]
    Validate["Validate Stored Inventory"]
    Modify["Modify Inventory Data"]
    Exists{"Object Exists?"}
    Match["PutObject with IfMatch"]
    NoneMatch["PutObject with IfNoneMatch: *"]
    Result{"Write Result"}
    Success["Return HTTP 200 / 201"]
    Conflict["Return HTTP 409 Conflict"]
    Error["Return HTTP 500"]

    Start --> Read
    Read --> Validate
    Validate --> Modify
    Modify --> Exists
    Exists -->|Yes| Match
    Exists -->|No| NoneMatch
    Match --> Result
    NoneMatch --> Result
    Result -->|Success| Success
    Result -->|Version Conflict| Conflict
    Result -->|Other Storage Error| Error
```

Apabila objek sudah tersedia, aplikasi menggunakan
IfMatch berdasarkan ETag yang diperoleh ketika
membaca data.

Apabila objek belum tersedia, aplikasi menggunakan
IfNoneMatch dengan nilai * untuk mencegah penimpaan
objek yang dibuat oleh request lain.

Jika conditional write ditolak karena konflik versi,
aplikasi menghasilkan HTTP 409 Conflict.

Client perlu membaca kondisi data terbaru dan
mengulangi operasi apabila diperlukan.

Mekanisme ini mengurangi risiko lost update, tetapi
tidak menghilangkan keterbatasan penyimpanan berbasis
satu objek JSON.

### 6.6 Stored Data Validation

Aplikasi melakukan validasi terhadap:

- Struktur utama penyimpanan berupa array JSON.
- Setiap record berupa object.
- Keberadaan dan validitas ID barang.
- Duplikasi ID barang.
- Kelengkapan atribut barang.
- Validitas nama, kategori, jumlah, dan kondisi barang.

Apabila data tersimpan tidak valid, aplikasi menolak
pemrosesan data tersebut dan menghasilkan storage error.

Mekanisme ini mencegah operasi CRUD melanjutkan
perubahan terhadap data inventaris yang tidak valid.

## 7. Security Architecture

### 7.1 Authentication and Authorization

Lambda Function URL menggunakan AWS_IAM sebagai
mekanisme autentikasi dan otorisasi.

Pengujian HTTP menggunakan request yang ditandatangani
melalui AWS Signature Version 4 dan kredensial sesi
AWS yang tersedia.

Function URL tidak direncanakan menggunakan autentikasi
NONE.

Client harus memiliki izin yang sesuai untuk mengakses
Function URL dan melakukan invocation terhadap Lambda.

Pengujian unsigned HTTP request direncanakan pada
Week 14 dengan expected status 403 Forbidden.

### 7.2 IAM Execution Role

AWS Lambda menggunakan LabRole yang disediakan oleh
lingkungan AWS Academy Sandbox.

Role tersebut digunakan untuk mengakses Amazon S3
dan menghasilkan log melalui Amazon CloudWatch.

Operasi utama yang dibutuhkan aplikasi meliputi:

- s3:GetObject
- s3:PutObject
- logs:CreateLogGroup
- logs:CreateLogStream
- logs:PutLogEvents

Conditional writes menggunakan operasi PutObject
dengan parameter kondisi yang sesuai.

LabRole merupakan role bawaan sandbox dengan kebijakan
yang dikelola oleh lingkungan AWS Academy.

Implementasi tidak mengklaim telah menerapkan custom
least-privilege IAM policy secara penuh.

Pada lingkungan produksi, izin akses sebaiknya dibatasi
hanya terhadap resource dan operasi yang diperlukan.

### 7.3 Storage Security

Target konfigurasi keamanan Amazon S3:

- Block All Public Access dalam kondisi aktif.
- Tidak terdapat bucket policy yang memberikan akses publik.
- Default encryption menggunakan SSE-S3.
- Objek baru dienkripsi menggunakan kunci yang dikelola Amazon S3.
- Akses aplikasi dilakukan melalui IAM execution role.

Konfigurasi tersebut telah diperiksa pada Week 12
dan perlu diverifikasi kembali pada Week 14.

### 7.4 Credential Management

- Kredensial AWS tidak ditanamkan dalam source code aplikasi.
- Lambda menggunakan kredensial dari execution role.
- Pengujian HTTP menggunakan AWS credential provider chain.
- Access key, secret key, session token, dan private key
  tidak boleh dimasukkan ke repository.
- File credentials dikecualikan melalui .gitignore.
- Screenshot mentah disimpan pada evidence/raw.
- Screenshot laporan diperiksa dan disensor apabila
  mengandung informasi sensitif.

Pemeriksaan repository dan riwayat Git telah dilakukan
secara lokal menggunakan pencarian pola kredensial.

Pemeriksaan tersebut tidak menggantikan audit keamanan
repository secara menyeluruh.

### 7.5 Application Security

Aplikasi menerapkan validasi input, validasi data
tersimpan, dan penanganan kesalahan.

Response kesalahan internal tidak menampilkan detail
teknis penyimpanan kepada client.

Detail kesalahan dicatat melalui application logging
untuk kebutuhan troubleshooting.

### 7.6 HTTP Status Handling

| Status | Description |
|---|---|
| 200 OK | Operasi berhasil |
| 201 Created | Barang berhasil dibuat |
| 400 Bad Request | Input atau request tidak valid |
| 403 Forbidden | Akses ditolak oleh mekanisme AWS |
| 404 Not Found | Barang atau endpoint tidak ditemukan |
| 405 Method Not Allowed | HTTP method tidak didukung |
| 409 Conflict | Konflik perubahan data inventaris |
| 500 Internal Server Error | Kesalahan internal atau penyimpanan |

HTTP 403 dapat dihasilkan oleh mekanisme akses AWS
sebelum request mencapai aplikasi.

## 8. Network Architecture

LabInventory menggunakan pendekatan serverless tanpa
merancang infrastruktur jaringan khusus seperti custom VPC,
subnet, NAT Gateway, atau Internet Gateway.

Aplikasi memanfaatkan jaringan yang dikelola AWS.

Client mengakses aplikasi melalui Lambda Function URL
menggunakan HTTPS dengan autentikasi AWS IAM.

Komunikasi antara AWS Lambda dan Amazon S3 dilakukan
menggunakan AWS SDK for Python melalui HTTPS dengan
izin dari execution role.

AWS Lambda dan Amazon S3 direncanakan berada pada region
yang sama, yaitu us-east-1.

Pendekatan ini mengurangi kompleksitas konfigurasi jaringan
dan sesuai dengan kebutuhan prototipe LabInventory.

## 9. Architecture Verification

### 9.1 Week 12 Local Testing

| Test category | Total | Result |
|---|---:|---|
| Inventory unit testing | 20 | PASS |
| AWS integration simulation testing | 15 | PASS |
| Total | 35 | PASS |

### 9.2 Week 12 AWS Functional Testing

| Test scenario | Expected status | Actual status | Result |
|---|---:|---:|---|
| GET initial inventory | 200 | 200 | PASS |
| POST create barang | 201 | 201 | PASS |
| GET read barang | 200 | 200 | PASS |
| PUT update barang | 200 | 200 | PASS |
| GET verify update | 200 | 200 | PASS |
| DELETE barang | 200 | 200 | PASS |
| GET final verification | 200 | 200 | PASS |
| POST invalid jumlah | 400 | 400 | PASS |
| DELETE barang not found | 404 | 404 | PASS |

Seluruh sembilan skenario pengujian fungsional dijalankan
melalui Lambda Test Event pada infrastruktur AWS Week 12.

### 9.3 Week 12 HTTP Connectivity Testing

Pengujian konektivitas HTTP dilakukan melalui AWS CloudShell
dengan mengirimkan request GET /barang ke Lambda Function URL.

Request menggunakan AWS Signature Version 4 untuk memenuhi
mekanisme autentikasi AWS_IAM.

Hasil pengujian:

- HTTP Status: 200.
- Message: Data inventaris berhasil dibaca.
- Total: 0.
- Data: [].

Pengujian membuktikan bahwa antarmuka HTTPS dapat diakses
oleh client yang memiliki otorisasi.

Pengujian HTTP langsung Week 12 baru mencakup metode GET,
sedangkan seluruh operasi CRUD diuji melalui Lambda Test Event.

### 9.4 Week 12 Storage and Monitoring Verification

Setelah rangkaian pengujian CRUD selesai, objek inventory.json
pada Amazon S3 diperiksa kembali.

Isi akhir objek adalah array JSON kosong ([]), sesuai dengan
hasil penghapusan barang pada pengujian Delete.

Log eksekusi berhasil ditemukan pada CloudWatch.

Konfigurasi Block Public Access dan default encryption
SSE-S3 telah diperiksa melalui Amazon S3 Console.

### 9.5 Week 14 Local Verification

| Test category | Total | Result |
|---|---:|---|
| Inventory and storage testing | 30 | PASS |
| Simulated AWS integration testing | 30 | PASS |
| HTTP API script testing | 18 | PASS |
| Total | 78 | PASS |

Pengujian lokal mencakup:

- Operasi CRUD.
- Validasi input.
- Validasi data tersimpan.
- Penanganan data rusak.
- Conditional writes.
- Storage conflicts.
- Recovery setelah konflik penyimpanan.
- Lambda routing dan response handling.
- Application logging.
- AWS Signature Version 4 request signing.
- Automated HTTP API testing workflow.

Pengujian menggunakan mock dan Botocore Stubber sehingga
tidak menggantikan pengujian pada infrastruktur AWS aktual.

### 9.6 Week 14 Deployment Package Verification

| Validation | Result |
|---|---|
| Deployment SDK regression testing | 78/78 PASS |
| ZIP integrity | PASS |
| Required files | PASS |
| Source code consistency | PASS |
| AWS SDK CA certificate check | PASS |
| Forbidden file check | PASS |
| Lambda size limits | PASS |
| Isolated module imports | PASS |
| Lambda handler validation | PASS |

Deployment package telah dipersiapkan untuk target
Python 3.11 dengan architecture x86_64.

Validasi dilakukan secara lokal dan belum membuktikan
keberhasilan deployment pada AWS Lambda aktual.

### 9.7 Week 14 Cloud Verification Plan

| Verification | Expected Result | Actual Status |
|---|---|---|
| Lambda redeployment | Deployment successful | PENDING |
| Lambda and S3 integration | Successful read and write | PENDING |
| Authenticated HTTP API testing | 10/10 scenarios passed | PENDING |
| Live CRUD verification | All four operations successful | PENDING |
| Persistence after redeployment | Data remains available | PENDING |
| Failure simulation | HTTP 500 and error log | PENDING |
| Application recovery | HTTP 200 after configuration restored | PENDING |
| Unsigned HTTP request | HTTP 403 | PENDING |
| CloudWatch monitoring | Application logs available | PENDING |
| S3 security configuration | Public access blocked and SSE-S3 | PENDING |
| IAM configuration | Required permissions available | PENDING |

Hasil aktual akan diperbarui setelah deployment dan
pengujian Week 14 selesai.

### 9.8 Persistence Verification

Pengujian persistensi direncanakan melalui tahapan:

1. Membuat barang menggunakan HTTP API.
2. Memastikan barang tersimpan pada Amazon S3.
3. Melakukan redeployment Lambda tanpa mengubah data S3.
4. Memverifikasi penggunaan execution environment baru.
5. Membaca kembali data barang menggunakan HTTP API.
6. Membandingkan ID dan seluruh atribut barang.
7. Membersihkan data pengujian.

Expected result adalah data inventaris tetap tersedia
meskipun execution environment Lambda mengalami perubahan.

Persistensi tidak mencakup kondisi ketika seluruh resource
AWS Sandbox telah dihapus.

### 9.9 Failure and Recovery Verification

Pengujian direncanakan dengan menggunakan konfigurasi
BUCKET_NAME yang tidak valid untuk mensimulasikan
kegagalan penyimpanan.

Alur pengujian:

1. Memverifikasi aplikasi dalam kondisi normal.
2. Mencatat konfigurasi BUCKET_NAME yang benar.
3. Mengubah BUCKET_NAME menjadi nama bucket pengujian
   yang dipastikan tidak tersedia.
4. Menunggu pembaruan konfigurasi Lambda selesai.
5. Mengirim request GET /barang.
6. Memverifikasi response HTTP 500.
7. Memeriksa error log pada CloudWatch.
8. Mengembalikan BUCKET_NAME ke konfigurasi awal.
9. Menunggu pembaruan konfigurasi Lambda selesai.
10. Mengirim kembali request GET /barang.
11. Memverifikasi response HTTP 200 dan data yang sesuai.

Pengujian tidak memerlukan penghapusan bucket, perubahan
IAM policy, atau penghapusan data inventaris.

Status pengujian aktual masih PENDING.

## 10. Architecture Limitations

- Implementasi masih berupa prototipe akademik.
- Penyimpanan menggunakan satu objek JSON pada Amazon S3.
- Operasi pembaruan menggunakan mekanisme read-modify-write.
- Conditional writes mengurangi risiko lost update, tetapi
  tidak menghilangkan keterbatasan skalabilitas.
- Client perlu menangani HTTP 409 apabila terjadi konflik.
- IAM execution role mengikuti kebijakan bawaan sandbox.
- Custom least-privilege IAM policy belum diterapkan
  secara penuh.
- Belum terdapat autentikasi pengguna pada tingkat aplikasi.
- Belum terdapat frontend atau graphical user interface.
- Belum dilakukan load testing dan performance benchmarking.
- Belum dilakukan penetration testing.
- Ketersediaan resource mengikuti masa aktif dan kebijakan
  lingkungan AWS Academy Sandbox.

Pengujian HTTP seluruh operasi CRUD, persistensi setelah
redeployment, dan failure recovery masih menunggu
verifikasi aktual Week 14.

## 11. Architecture Decisions and Future Improvements

### 11.1 Architecture Decisions

| Decision | Reason | Trade-off |
|---|---|---|
| Track C — Serverless | Mengurangi pengelolaan server | Bergantung pada layanan AWS terkelola |
| Lambda Function URL | Menyediakan HTTPS langsung | Fitur API management lebih terbatas |
| Amazon S3 | Penyimpanan sederhana untuk satu entitas | Kurang sesuai untuk akses data granular |
| AWS IAM | Menggunakan autentikasi bawaan AWS | Client memerlukan kredensial dan izin AWS |
| LabRole | Menyesuaikan lingkungan sandbox | Least privilege belum diterapkan secara penuh |
| ETag and conditional writes | Mengurangi risiko lost update | Client perlu menangani konflik |
| CloudWatch | Monitoring dan troubleshooting | Log memerlukan pengelolaan retention |
| ZIP deployment | Deployment sederhana dan dapat divalidasi | Build dan deployment masih dilakukan manual |

Lambda Function URL dipilih sebagai antarmuka HTTP karena
dapat menyediakan endpoint HTTPS langsung terhadap Lambda
tanpa menambahkan komponen Amazon API Gateway.

Amazon S3 digunakan karena kebutuhan prototipe masih
sederhana dan menggunakan satu entitas utama.

Pemilihan Lambda Function URL dan Amazon S3 merupakan
adaptasi Track C untuk kebutuhan prototipe dan lingkungan
AWS Academy Sandbox.

### 11.2 Future Improvements

Apabila sistem dikembangkan lebih lanjut, beberapa
peningkatan yang dapat dipertimbangkan meliputi:

- Amazon DynamoDB untuk penyimpanan data per entitas
  dan pengelolaan akses data secara lebih granular.
- Amazon API Gateway untuk pengelolaan API yang lebih luas.
- Custom IAM policy berdasarkan prinsip least privilege.
- Autentikasi dan otorisasi pengguna pada tingkat aplikasi.
- Strategi retry dan penanganan konflik pada client.
- Frontend untuk mempermudah pengelolaan inventaris.
- Infrastructure as Code.
- Automated deployment dan pengujian end-to-end.
- Pengujian keamanan, performa, dan skalabilitas.

Peningkatan tersebut merupakan usulan pengembangan,
bukan bagian dari infrastruktur yang telah diimplementasikan.

## 12. Implementation Status

### 12.1 Week 12 Baseline

| Component | Status |
|---|---|
| Architecture design | COMPLETED |
| AWS provisioning | COMPLETED |
| AWS Lambda deployment | COMPLETED |
| Amazon S3 integration | VERIFIED |
| Lambda functional testing | PASSED — 9/9 |
| Authenticated HTTP GET | PASSED — HTTP 200 |
| CloudWatch monitoring | VERIFIED |
| Basic S3 security | VERIFIED |

### 12.2 Week 14 Implementation

| Component | Status |
|---|---|
| Architecture track selection | COMPLETED |
| Application reliability improvements | COMPLETED |
| Stored data validation | COMPLETED |
| Conditional writes implementation | COMPLETED |
| Application logging improvements | COMPLETED |
| Automated testing | PASSED — 78/78 |
| Automated HTTP API testing script | COMPLETED |
| Deployment package preparation | COMPLETED |
| Deployment package validation | PASSED |
| Target architecture documentation | COMPLETED |
| AWS redeployment | PENDING |
| Actual HTTP API testing | PENDING |
| Persistence verification | PENDING |
| Failure and recovery verification | PENDING |
| Security and monitoring verification | PENDING |
| Final as-built architecture | PENDING |
| Resource cleanup | PENDING |

**Overall Week 14 Architecture Status: IN PROGRESS**

Arsitektur Week 12 telah berhasil diimplementasikan
menggunakan AWS Lambda, Amazon S3, IAM execution role,
Lambda Function URL, dan Amazon CloudWatch.

Pengembangan Week 14 mempertahankan arsitektur utama
dengan peningkatan reliability, data consistency,
application logging, dan automated testing.

Seluruh pengujian lokal dan validasi deployment package
telah berhasil diselesaikan.

Diagram as-built dan status implementasi final akan
diperbarui berdasarkan resource AWS yang benar-benar
digunakan dan hasil pengujian aktual Week 14.

---

## Related Documentation

- [Project README](../README.md)
- [Design Brief](design-brief.md)
- [Deployment Plan](deployment-plan.md)
- [Testing Plan](testing-plan.md)
- [Evidence Documentation](../evidence/README.md)
