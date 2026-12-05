import csv

file_masuk = "books_raw.csv"
file_keluar = "books_clean.csv"

with open(file_masuk, newline="", encoding="utf-8-sig") as file:
    rows = list(csv.DictReader(file))

# Gunakan waktu dari baris pertama sebagai waktu snapshot
waktu_snapshot = rows[0]["scraped_at"]

for row in rows:
    row["scraped_at"] = waktu_snapshot

    # Bersihkan karakter yang mengganggu nilai harga
    row["price_excl_tax_gbp"] = (
        row["price_excl_tax_gbp"].replace("Â", "").replace("£", "").strip()
    )
    row["price_incl_tax_gbp"] = (
        row["price_incl_tax_gbp"].replace("Â", "").replace("£", "").strip()
    )
    row["tax_gbp"] = (
        row["tax_gbp"].replace("Â", "").replace("£", "").strip()
    )

with open(file_keluar, "w", newline="", encoding="utf-8-sig") as file:
    kolom = rows[0].keys()
    writer = csv.DictWriter(file, fieldnames=kolom)
    writer.writeheader()
    writer.writerows(rows)

print("Selesai. Data bersih disimpan di", file_keluar)
print("Jumlah baris:", len(rows))
print("Waktu snapshot:", waktu_snapshot)
print("Contoh harga bersih:", rows[0]["price_excl_tax_gbp"])