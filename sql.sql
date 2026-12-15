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
    link TEXT,               -- Makalenin orijinal linkini tutmak için
    islem_durumu TEXT        -- PDF'in inip inmediğini takip etmek için
);