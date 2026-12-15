import os
import undetected_chromedriver as uc

# İndirme klasörü: ACAR_INDIRME_KLASORU ortam değişkeniyle değiştirilebilir,
# verilmezse proje klasöründeki PDF/ klasörü kullanılır.
INDIRME_KLASORU = os.environ.get(
    "ACAR_INDIRME_KLASORU",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "PDF"),
)
os.makedirs(INDIRME_KLASORU, exist_ok=True)
DB_YOLU = os.path.join(INDIRME_KLASORU, "akademik_kunye.db")

def chrome_ayarlarini_al():
    # undetected-chromedriver için özel ayarlar
    ayarlar = uc.ChromeOptions()
    ayarlar.add_argument("--disable-gpu")
    ayarlar.add_argument("--no-sandbox")
    
    # PDF'leri otomatik indirme ayarı
    prefs = {
        "download.default_directory": INDIRME_KLASORU,
        "download.prompt_for_download": False,
        "plugins.always_open_pdf_externally": True
    }
    ayarlar.add_experimental_option("prefs", prefs)
    return ayarlar