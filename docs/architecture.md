# Architecture Design — LabInventory

## 1. Architecture Overview

LabInventory adalah prototipe inventaris laboratorium dengan Track C — Serverless, menggunakan AWS Lambda, Lambda Function URL, Amazon S3, IAM dan CloudWatch. Implementasi Week 14 diverifikasi pada 2 Desember 2026 di AWS Academy Cloud Foundations Sandbox, region `us-east-1`.

## 2. Architecture Diagram

### 2.1 Week 14 As-Built Architecture

![As-built AWS architecture](architecture.png)

[Diagram editable (draw.io)](architecture.drawio)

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

Diagram Mermaid menggambarkan komponen yang digunakan pada deployment
Week 14. Diagram AWS dalam format PNG dan draw.io diperiksa secara terpisah
untuk memastikan kesesuaian label dan alur.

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

| Component | Verified configuration |
|---|---|
| AWS Lambda | labinventory-crud; Python 3.11; x86_64; 128 MB; timeout 15 s; ephemeral storage 512 MB |
| Handler | src.lambda_function.lambda_handler |
| S3 | labinventory-534903-20261125; inventory.json; Standard; private; SSE-S3 |
| Environment variables | BUCKET_NAME=labinventory-534903-20261125; OBJECT_KEY=inventory.json |
| IAM | LabRole |
| Function URL | HTTPS; AWS_IAM; BUFFERED; CORS not enabled |
| CloudWatch | /aws/lambda/labinventory-crud; Standard; retention Never expire |

Konfigurasi akhir telah dipulihkan setelah pengujian. Detail package dan prosedur provisioning tersedia pada [Deployment Plan](deployment-plan.md).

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

## 6. Data Flow and Consistency

| Operation | Data flow | Success |
|---|---|---|
| POST /barang | Validasi input, baca dan validasi inventaris, buat ID unik, tambah record, conditional PutObject | 201 |
| GET /barang | GetObject, validasi data tersimpan, kembalikan daftar dan total | 200 |
| PUT /barang/{id_barang} | Validasi input, baca inventaris, cari ID, ganti atribut dengan ID tetap, conditional PutObject | 200 |
| DELETE /barang/{id_barang} | Baca inventaris, cari dan hapus record, conditional PutObject | 200 |

Delete menghapus record, bukan objek S3.

### 6.1 Data Consistency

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

### 6.2 Stored Data Validation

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

Function URL menggunakan AWS_IAM, bukan NONE.

Client harus memiliki izin yang sesuai untuk mengakses
Function URL dan melakukan invocation terhadap Lambda.

Unsigned HTTP request pada Week 14 menghasilkan HTTP 403 Forbidden
pada kedua rangkaian pengujian HTTP.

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

Konfigurasi keamanan Amazon S3:

- Block All Public Access dalam kondisi aktif.
- Default encryption menggunakan SSE-S3.
- Objek baru dienkripsi menggunakan kunci yang dikelola Amazon S3.
- Akses aplikasi dilakukan melalui IAM execution role.

Keempat pengaturan Block Public Access bernilai true dan default encryption
AES256 (SSE-S3) telah diverifikasi pada Week 14. Pemeriksaan ini bukan
audit menyeluruh seluruh kebijakan akses bucket.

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

Pemeriksaan pola kredensial awal telah dilakukan secara lokal; audit akhir repository dicatat terpisah.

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

AWS Lambda dan Amazon S3 berada pada region
yang sama, yaitu us-east-1.

Pendekatan ini mengurangi kompleksitas konfigurasi jaringan
dan sesuai dengan kebutuhan prototipe LabInventory.

## 9. Architecture Verification

| Verification | Actual result |
|---|---|
| Local and simulated automated tests | 78/78 PASS |
| Live HTTP API | 10/10 PASS pada masing-masing dua eksekusi |
| Persistence | Record identik setelah memory 128 → 256 → 128 MB; log stream baru dan INIT_START teramati |
| Failure/recovery | HTTP 200 → 500 → 200; NoSuchBucket tercatat; data tetap sama |
| Security and monitoring | AWS_IAM, unsigned 403, S3 public access blocks, SSE-S3 dan CloudWatch terverifikasi |
| Cleanup | DELETE 200; GET total 0; S3 [] |

Konflik concurrent write HTTP 409 diuji melalui simulasi lokal, bukan pengujian konflik live. Persistensi tidak diuji setelah terminasi sandbox. Hasil lengkap dan prosedur replikasi tersedia pada [Testing Plan](testing-plan.md) dan [Evidence Index](../evidence/README.md).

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

Pengujian HTTP CRUD, persistensi setelah perubahan execution environment,
dan failure recovery telah berhasil. Konflik concurrent write belum diuji
secara live; pengujian konflik dilakukan dengan simulasi lokal.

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

Arsitektur Week 14 berhasil di-deploy dan diverifikasi selama sesi AWS pada 2 Desember 2026. End Lab memulai terminasi resource; penyelesaian terminasi dan ketersediaan endpoint setelahnya tidak diverifikasi.

## Related Documentation

- [Project README](../README.md)
- [Design Brief](design-brief.md)
- [Deployment Plan](deployment-plan.md)
- [Testing Plan](testing-plan.md)
- [Evidence Index](../evidence/README.md)
