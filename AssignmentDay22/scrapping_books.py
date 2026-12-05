import requests
import csv
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from datetime import datetime

# Halaman awal Books to Scrape
page_url = "https://books.toscrape.com/"

# Tempat menyimpan hasil scraping sementara
data_buku = []

# Scrape katalog sampai tidak ada tombol "next"
while page_url:
    print("Membaca halaman:", page_url)

    halaman = requests.get(page_url)
    halaman.raise_for_status()
    soup = BeautifulSoup(halaman.text, "html.parser")

    # Ambil semua kartu buku dari halaman katalog
    daftar_buku = soup.select("article.product_pod")

    for kartu in daftar_buku:
        link_buku = kartu.select_one("h3 a")
        url_buku = urljoin(page_url, link_buku["href"])

        # Buka halaman detail buku
        halaman_detail = requests.get(url_buku)
        halaman_detail.raise_for_status()
        soup_detail = BeautifulSoup(halaman_detail.text, "html.parser")

        judul = soup_detail.select_one("div.product_main h1").get_text(strip=True)

        # Ambil kategori dari breadcrumb
        breadcrumb = soup_detail.select("ul.breadcrumb li a")
        if breadcrumb:
            kategori = breadcrumb[-1].get_text(strip=True)
        else:
            kategori = ""

        # Ambil informasi dari tabel Product Information
        info_buku = {}

        for baris in soup_detail.select("table.table-striped tr"):
            nama_kolom = baris.select_one("th").get_text(strip=True)
            isi_kolom = baris.select_one("td").get_text(strip=True)
            info_buku[nama_kolom] = isi_kolom

        # Hilangkan simbol £ supaya harga bisa dibaca sebagai angka
        harga_sebelum_pajak = info_buku.get(
            "Price (excl. tax)", ""
        ).replace("£", "")

        harga_setelah_pajak = info_buku.get(
            "Price (incl. tax)", ""
        ).replace("£", "")

        pajak = info_buku.get("Tax", "").replace("£", "")

        # Ambil status stok dan jumlah barang yang tersedia
        stok = info_buku.get("Availability", "")
        tersedia = "In stock" in stok

        if "(" in stok:
            jumlah_stok = stok.split("(")[1].split(" ")[0]
        else:
            jumlah_stok = "0"

        # Ambil rating dari class, misalnya "star-rating Three"
        elemen_rating = soup_detail.select_one("p.star-rating")
        rating = ""

        if elemen_rating:
            kelas_rating = elemen_rating.get("class", [])

            if "One" in kelas_rating:
                rating = 1
            elif "Two" in kelas_rating:
                rating = 2
            elif "Three" in kelas_rating:
                rating = 3
            elif "Four" in kelas_rating:
                rating = 4
            elif "Five" in kelas_rating:
                rating = 5

        # Simpan data buku ke dalam daftar
        data_buku.append({
            "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "upc": info_buku.get("UPC", ""),
            "title": judul,
            "category": kategori,
            "product_type": info_buku.get("Product Type", ""),
            "price_excl_tax_gbp": harga_sebelum_pajak,
            "price_incl_tax_gbp": harga_setelah_pajak,
            "tax_gbp": pajak,
            "availability": stok,
            "in_stock": tersedia,
            "stock_quantity": jumlah_stok,
            "number_of_reviews": info_buku.get("Number of reviews", "0"),
            "rating": rating,
            "product_url": url_buku
        })

        print("  Berhasil mengambil:", judul)

        # Beri jeda singkat sebelum membuka buku berikutnya
        time.sleep(0.1)

    # Cari tombol next untuk pindah ke halaman katalog berikutnya
    tombol_next = soup.select_one("li.next a")

    if tombol_next:
        page_url = urljoin(page_url, tombol_next["href"])
    else:
        page_url = None

# Simpan hasil ke file CSV
nama_file = "books_raw.csv"

kolom = [
    "scraped_at",
    "upc",
    "title",
    "category",
    "product_type",
    "price_excl_tax_gbp",
    "price_incl_tax_gbp",
    "tax_gbp",
    "availability",
    "in_stock",
    "stock_quantity",
    "number_of_reviews",
    "rating",
    "product_url"
]

with open(nama_file, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=kolom)
    writer.writeheader()
    writer.writerows(data_buku)

print("Selesai. Jumlah buku:", len(data_buku))
print("Data disimpan di:", nama_file)