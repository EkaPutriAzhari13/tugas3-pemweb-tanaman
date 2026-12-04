import json
from pathlib import Path
from database import SessionLocal
from models import Kategori, Item

db = SessionLocal()
data_path = Path(__file__).resolve().parent.parent / "frontend" / "public" / "data" / "koleksi.json"
data = json.loads(data_path.read_text(encoding="utf-8"))

if db.query(Item).count() == 0:
    cache_kat = {}
    for row in data:
        nama_kat = row["kategori"]
        if nama_kat not in cache_kat:
            kat = db.query(Kategori).filter(Kategori.nama == nama_kat).first()
            if not kat:
                kat = Kategori(nama=nama_kat)
                db.add(kat)
                db.flush()
            cache_kat[nama_kat] = kat.id

        db.add(Item(
            judul=row["judul"],
            kategori_id=cache_kat[nama_kat],
            nama_latin=row["namaLatin"],
            frekuensi_siram=row["frekuensiSiram"],
            kebutuhan_cahaya=row["kebutuhanCahaya"],
        ))
    db.commit()
    print("Seed 10 data tanaman berhasil")
else:
    print("Data sudah ada, skip seed")

db.close()