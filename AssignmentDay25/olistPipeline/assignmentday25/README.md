<div align="center">

# Building End-to-End Data Pipeline

### Olist Data Pipeline dengan dbt

**Assignment Data Engineering DE16 · Day 25**

</div>

## Tentang Proyek

Project ini membangun pipeline transformasi data e-commerce Olist menggunakan PostgreSQL dan dbt. Lima tabel data mentah di schema `olist_dw` dibersihkan melalui model staging, lalu digunakan untuk membentuk model mart `fct_orders` dan `dim_customers`.

> Project ini dibuat sebagai bagian dari Assignment Data Engineering DE16, Day 25.

## Tujuan

- Menghubungkan dbt ke database PostgreSQL.
- Mendaftarkan lima tabel mentah sebagai dbt sources.
- Membuat model staging untuk membersihkan dan menyesuaikan tipe data.
- Membuat model mart untuk analisis pesanan dan pelanggan.
- Memvalidasi kualitas data menggunakan generic test dan singular test.
- Mendokumentasikan model, kolom, source, dan hubungan antarmodel dengan dbt Docs.

## Teknologi

- PostgreSQL
- dbt Core
- dbt-postgres
- Dataset e-commerce Olist

## Struktur Pipeline

Data mengalir dari tabel mentah di schema `olist_dw`, menuju model staging, lalu model mart.

```text
olist_dw.customers       → stg_customers       → dim_customers
olist_dw.orders          → stg_orders          ┐
olist_dw.order_items     → stg_order_items     ├→ fct_orders → assert_order_totals_non_negative
olist_dw.order_payments  → stg_order_payments  ┘
olist_dw.products        → stg_products
```

Model staging merapikan kolom, menangani nilai kosong, dan mengubah tipe data agar siap dipakai pada tahap berikutnya.

## Model

### Staging

| Model | Fungsi |
| --- | --- |
| `stg_customers` | Membersihkan dan memilih kolom pelanggan. |
| `stg_orders` | Membersihkan data pesanan dan kolom waktu. |
| `stg_order_items` | Merapikan data item pada setiap pesanan. |
| `stg_order_payments` | Merapikan tipe dan nilai pembayaran. |
| `stg_products` | Membersihkan data produk dan atributnya. |

### Marts

| Model | Grain | Fungsi |
| --- | --- | --- |
| `dim_customers` | Satu baris per `customer_id` | Menyediakan atribut pelanggan untuk analisis. |
| `fct_orders` | Satu baris per `order_id` | Menyediakan status dan waktu pesanan beserta total item, freight, dan pembayaran. |

Pada `fct_orders`, data item dan pembayaran diringkas terlebih dahulu per pesanan sebelum digabungkan. Cara ini menjaga grain satu baris per pesanan dan menghindari penggandaan nilai akibat join langsung ke tabel detail.

## Pengujian Data

Project menggunakan generic test untuk memeriksa keunikan, nilai kosong, nilai yang diperbolehkan, dan hubungan antarmodel. Singular test `assert_order_totals_non_negative` memeriksa agar total item, freight, dan pembayaran tidak bernilai negatif.

Hasil pemeriksaan terakhir: **16 PASS, 0 WARN, dan 0 ERROR**. Hasil ini terdiri dari 7 view model dan 9 data test.

## Menjalankan Project

Pastikan PostgreSQL aktif, database `day25assignment_db` tersedia, dan koneksi dbt sudah dikonfigurasi di `~/.dbt/profiles.yml`. Jangan menyimpan password atau kredensial database di repository.

Jalankan perintah berikut dari folder `assignmentday25`:

```bash
dbt debug
dbt build
dbt docs generate
dbt docs serve
```

`dbt build` menjalankan model dan test. Setelah `dbt docs generate` selesai, `dbt docs serve` membuka dokumentasi dbt secara lokal. Jika port default sudah digunakan, jalankan:

```bash
dbt docs serve --host 127.0.0.1 --port 8081
```

## Dokumentasi dan Lineage

Model, kolom, source, serta tabel source didokumentasikan dalam file YAML. dbt Docs menyediakan katalog model dan lineage graph untuk menelusuri hubungan dari source sampai model mart dan test.

![Lineage graph pipeline Olist](screenshots/dbt-lineage.png)

*Gambar 1. Lineage graph menunjukkan alur lima tabel source menuju model staging dan mart.*

## Validasi Hasil Mart

Model `fct_orders` diverifikasi di PostgreSQL. Hasil pemeriksaan menunjukkan 99.441 baris dan 99.441 `order_id` unik, sesuai grain satu baris per pesanan.

![Validasi jumlah baris dan order unik pada fct_orders](screenshots/fct-orders-validation.png)

*Gambar 2. Pemeriksaan jumlah baris dan jumlah order unik pada `fct_orders`.*

## Hasil Build dan Dokumentasi Source

Build terakhir menjalankan seluruh model dan data test tanpa error.

![Hasil dbt build](screenshots/dbt-build.png)

*Gambar 3. Hasil `dbt build`: 16 PASS dan 0 ERROR.*

Source `olist_raw` dan kelima tabelnya juga memiliki deskripsi yang tampil di dbt Docs.

![Dokumentasi source Olist di dbt Docs](screenshots/dbt-source-docs.png)

*Gambar 4. Deskripsi source `olist_raw` dan deskripsi kelima tabel source.*

## Praktik yang Diterapkan

- Memisahkan transformasi staging dari model mart agar fungsi tiap tahap mudah dipahami.
- Menggunakan `source()` untuk mereferensikan tabel mentah dan `ref()` untuk hubungan antarmodel.
- Menentukan grain model mart secara jelas.
- Mengagregasi tabel detail sebelum join untuk menjaga nilai total dan grain pesanan.
- Menambahkan test kualitas data pada kolom penting dan hubungan antarmodel.
- Menulis deskripsi untuk source, tabel, model, dan kolom agar data lebih mudah ditelusuri.
- Menyimpan konfigurasi kredensial di luar repository.

## Catatan

File `profiles.yml` dan kredensial database tidak disertakan dalam repository. CSV sumber dan folder hasil sementara dbt seperti `target/` serta environment virtual juga tidak perlu dimasukkan kecuali diminta oleh instruksi pengumpulan.