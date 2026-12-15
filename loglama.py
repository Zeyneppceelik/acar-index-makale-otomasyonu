import logging
import os
from logging.handlers import RotatingFileHandler

# --- EN TEMİZ ÇÖZÜM: DOSYAYI DİREKT MEVCUT KLASÖRE KAYDET ---
# os.path.dirname(__file__) komutu, bu dosyanın bulunduğu klasörü (senin acar klasörünü) bulur
MEVCUT_KLASOR = os.path.dirname(os.path.abspath(__file__))
LOG_DOSYASI = os.path.join(MEVCUT_KLASOR, "acar_sistem.log")

# --- LOG AYARLARI ---
# 1. Formatlayıcı: Logların nasıl görüneceğini belirler (Zaman - Seviye - Mesaj)
log_formati = logging.Formatter(
    '[%(asctime)s] [%(levelname)s]: %(message)s', 
    datefmt='%Y-%m-%d %H:%M:%S'
)

# 2. Dosya Kaydedici
dosya_isleyici = RotatingFileHandler(
    LOG_DOSYASI, 
    maxBytes=5*1024*1024, 
    backupCount=3, 
    encoding='utf-8'
)
dosya_isleyici.setFormatter(log_formati)
dosya_isleyici.setLevel(logging.INFO)

# 3. Konsol Çıktısı 
konsol_isleyici = logging.StreamHandler()
konsol_isleyici.setFormatter(log_formati)
konsol_isleyici.setLevel(logging.INFO)

# 4. Logger'ı Oluştur ve Yapılandır
logger = logging.getLogger("AcarScraper")
logger.setLevel(logging.INFO)

# Tekrarlı log basımını engellemek için mevcut işleyicileri temizle ve yenilerini ekle
if logger.hasHandlers():
    logger.handlers.clear()

logger.addHandler(dosya_isleyici)
logger.addHandler(konsol_isleyici)

# --- KOLAY KULLANIM FONKSİYONLARI ---
def log_bilgi(mesaj):
    logger.info(mesaj)

def log_uyari(mesaj):
    logger.warning(mesaj)

def log_hata(mesaj, hata_detayi=None):
    if hata_detayi:
        logger.error(f"{mesaj} | Detay: {hata_detayi}")
    else:
        logger.error(mesaj)