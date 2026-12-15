import os
import time
import undetected_chromedriver as uc

from ayarlar import chrome_ayarlarini_al, INDIRME_KLASORU
from crawler import dergi_linklerini_topla, linkleri_topla
from indirici import makaleleri_indir
from veritabani import veritabanini_hazirla

TUM_DERGILER_SAYFASI = "https://www.acarindex.com/search?type=journal" 

def baslat():
    print("\n--- SİSTEM BAŞLATILIYOR ---")
    veritabanini_hazirla()

    print("Tarayıcı hazırlanıyor...")
    tarayici = uc.Chrome(options=chrome_ayarlarini_al(), version_main=150)

    try:
        
        print("\nSiteye ilk giriş yapılıyor...")
        tarayici.get(TUM_DERGILER_SAYFASI)
        
        print("\nTarama başlıyor...\n")
        
        tum_dergiler = dergi_linklerini_topla(tarayici, TUM_DERGILER_SAYFASI)

        for sira, dergi_linki in enumerate(tum_dergiler, 1):
            print(f"\n==================================================")
            print(f"   >>> DERGİ DEĞİŞTİRİLİYOR: [{sira}/{len(tum_dergiler)}] <<<")
            print(f"   >>> Hedef: {dergi_linki} <<<")
            print(f"==================================================")
            
            toplanan_makaleler = linkleri_topla(tarayici, dergi_linki)
            
            if toplanan_makaleler:
                makaleleri_indir(tarayici, toplanan_makaleler)
            else:
                print("Bu dergide makale bulunamadı, bir sonrakine geçiliyor.")

    except Exception as e:
        print("Sistemde genel bir hata oluştu:", e)

    finally:
        try:
            if tarayici:
                tarayici.quit()
        except Exception:
            pass
        print(f"\nİşlem bitti! Bütün veriler ve PDF'ler {INDIRME_KLASORU} klasöründe.")
        os._exit(0)

if __name__ == "__main__":
    baslat()