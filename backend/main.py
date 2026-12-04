import os
import json
import asyncio
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Kategori, Item

load_dotenv()
MODE_TIRUAN = os.getenv("MODE_TIRUAN", "true").lower() == "true"

app = FastAPI(title="API Koleksi Tanaman Hias + AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ItemPayload(BaseModel):
    judul: str
    kategori: str
    namaLatin: str
    frekuensiSiram: str
    kebutuhanCahaya: str

class SaranIn(BaseModel):
    judul: str = Field(..., min_length=3, max_length=150)

class SaranOut(BaseModel):
    kategori: str
    namaLatin: str
    frekuensiSiram: str
    kebutuhanCahaya: str
    keyakinan: float = Field(..., ge=0.0, le=1.0)

def serialize_item(item: Item):
    return {
        "id": str(item.id),
        "judul": item.judul,
        "kategori": item.kategori_rel.nama,
        "namaLatin": item.nama_latin,
        "frekuensiSiram": item.frekuensi_siram,
        "kebutuhanCahaya": item.kebutuhan_cahaya,
    }

def get_or_create_kategori(db: Session, nama: str) -> Kategori:
    kat = db.query(Kategori).filter(Kategori.nama == nama).first()
    if not kat:
        kat = Kategori(nama=nama)
        db.add(kat)
        db.flush()
    return kat

@app.get("/kategori")
def get_kategori(db: Session = Depends(get_db)):
    return [{"id": k.id, "nama": k.nama} for k in db.query(Kategori).order_by(Kategori.nama).all()]

@app.get("/items")
def get_items(db: Session = Depends(get_db)):
    items = db.query(Item).order_by(Item.id).all()
    return [serialize_item(i) for i in items]

@app.post("/items", status_code=201)
def create_item(data: ItemPayload, db: Session = Depends(get_db)):
    kat = get_or_create_kategori(db, data.kategori)
    baru = Item(
        judul=data.judul,
        kategori_id=kat.id,
        nama_latin=data.namaLatin,
        frekuensi_siram=data.frekuensiSiram,
        kebutuhan_cahaya=data.kebutuhanCahaya,
    )
    db.add(baru)
    db.commit()
    db.refresh(baru)
    return serialize_item(baru)

@app.put("/items/{item_id}")
def update_item(item_id: int, data: ItemPayload, db: Session = Depends(get_db)):
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    kat = get_or_create_kategori(db, data.kategori)
    item.judul = data.judul
    item.kategori_id = kat.id
    item.nama_latin = data.namaLatin
    item.frekuensi_siram = data.frekuensiSiram
    item.kebutuhan_cahaya = data.kebutuhanCahaya
    db.commit()
    db.refresh(item)
    return serialize_item(item)

@app.delete("/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    db.delete(item)
    db.commit()
    return {"pesan": f"Item {item_id} berhasil dihapus"}

@app.post("/ai/saran", response_model=SaranOut)
async def saran_ai_tanaman(payload: SaranIn):
    if MODE_TIRUAN:
        await asyncio.sleep(2)
        nama = payload.judul.lower()
        if "kaktus" in nama:
            hasil = {"kategori": "Kaktus", "namaLatin": "Cactaceae sp.", "frekuensiSiram": "1 kali seminggu", "kebutuhanCahaya": "Cahaya matahari langsung", "keyakinan": 0.9}
        elif "pakis" in nama:
            hasil = {"kategori": "Paku-pakuan", "namaLatin": "Nephrolepis sp.", "frekuensiSiram": "3 kali seminggu", "kebutuhanCahaya": "Teduh lembap", "keyakinan": 0.88}
        elif "lidah" in nama or "sukulen" in nama:
            hasil = {"kategori": "Sukulen", "namaLatin": "Sansevieria sp.", "frekuensiSiram": "1-2 kali seminggu", "kebutuhanCahaya": "Cahaya tidak langsung", "keyakinan": 0.86}
        else:
            hasil = {"kategori": "Tanaman daun", "namaLatin": f"{payload.judul.title()} sp.", "frekuensiSiram": "2 kali seminggu", "kebutuhanCahaya": "Cahaya terang tidak langsung", "keyakinan": 0.82}
        raw = json.dumps(hasil)
    else:
        raise HTTPException(status_code=502, detail="LLM_API_KEY belum diisi di .env")

    try:
        return SaranOut(**json.loads(raw))
    except (json.JSONDecodeError, ValidationError):
        raise HTTPException(status_code=502, detail="Keluaran AI tidak valid")