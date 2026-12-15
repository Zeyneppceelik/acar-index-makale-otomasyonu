import sqlite3
import os
from ayarlar import INDIRME_KLASORU, DB_YOLU # Yolları tek merkezden çekiyoruz

def veritabanini_hazirla():
    os.makedirs(INDIRME_KLASORU, exist_ok=True)
    baglanti = sqlite3.connect(DB_YOLU)
    imlec = baglanti.cursor()
    
    # Tabloyu oluşturma komutu
    imlec.execute("""
        CREATE TABLE IF NOT EXISTS akademik_kunye (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            baslik TEXT,
            yazarlar TEXT,
            yil INTEGER,
            dergi TEXT,
            doi TEXT,
            issn TEXT,
            cilt_sayi TEXT,
            ozet TEXT,
            anahtar_kelimeler TEXT,
            link TEXT,
            islem_durumu TEXT
        )
    """)
    baglanti.commit()
    baglanti.close()
    print(f" -> SQLite Veritabanı ({os.path.basename(DB_YOLU)}) bağlandı ve tablo hazır!")

def makale_kaydet(veri_listesi):
    # Dışarıdan gelen verileri veritabanına ekler
    baglanti = sqlite3.connect(DB_YOLU)
    imlec = baglanti.cursor()
    
    imlec.execute("""
        INSERT INTO akademik_kunye (
            baslik, yazarlar, yil, dergi, doi, issn, 
            cilt_sayi, ozet, anahtar_kelimeler, link, islem_durumu
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, veri_listesi)
    
    baglanti.commit()
    baglanti.close()