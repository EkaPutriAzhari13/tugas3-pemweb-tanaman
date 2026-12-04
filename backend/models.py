from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Kategori(Base):
    __tablename__ = "kategori"

    id = Column(Integer, primary_key=True, index=True)
    nama = Column(String(100), nullable=False, unique=True)

    items = relationship("Item", back_populates="kategori_rel")

class Item(Base):
    __tablename__ = "item"

    id = Column(Integer, primary_key=True, index=True)
    judul = Column(String(150), nullable=False)
    kategori_id = Column(Integer, ForeignKey("kategori.id", ondelete="RESTRICT"), nullable=False)
    nama_latin = Column(String(150), nullable=False)
    frekuensi_siram = Column(Text, nullable=False)
    kebutuhan_cahaya = Column(String(150), nullable=False)

    kategori_rel = relationship("Kategori", back_populates="items")