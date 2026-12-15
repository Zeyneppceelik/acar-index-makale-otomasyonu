from selenium.webdriver.common.by import By
import time
import re

def guvenlik_kontrol_et(tarayici):
    try:
        time.sleep(2)
        baslik = tarayici.title.lower()
        if "just a moment" in baslik or "cloudflare" in baslik or "attention" in baslik or "robot" in baslik or "doğrulama" in baslik:
            print("\n⚠️ SİTE GÜVENLİK DUVARI (CAPTCHA) ÇIKARDI!")
            input("--> Lütfen tarayıcıdan doğrulamayı çözün, sayfa normale dönünce siyah ekrana gelip ENTER'a basın...")
            time.sleep(3)
    except:
        pass

# --- 1. AŞAMA: TÜM DERGİLERİ BULMA ---
def dergi_linklerini_topla(tarayici, dergiler_ana_sayfasi):
    dergi_linkleri = []
    print("\n--- SİTEDEKİ TÜM DERGİLER ARANIYOR ---")
    tarayici.get(dergiler_ana_sayfasi)
    time.sleep(4)
    guvenlik_kontrol_et(tarayici)

    sayfa_no = 1
    while True:
        print(f"Dergi Listesi Sayfa {sayfa_no} taranıyor...")
        butun_linkler = tarayici.find_elements(By.TAG_NAME, "a")
        
        for eleman in butun_linkler:
            href = eleman.get_attribute("href")
            # /sayi/ takıntısını dergi ararken de tamamen kaldırdık
            if href and "/journals/" in href.lower() and "/sayi/" not in href.lower() and "/issue/" not in href.lower():
                temiz_href = href.split("?")[0].rstrip("/")
                if temiz_href not in dergi_linkleri:
                    dergi_linkleri.append(temiz_href)
        
        try:
            sonraki_buton = tarayici.find_element(By.XPATH, "//a[contains(text(), 'Sonraki') or contains(text(), '»') or contains(text(), 'Next') or @rel='next']")
            tarayici.execute_script("arguments[0].scrollIntoView();", sonraki_buton)
            time.sleep(1)
            tarayici.execute_script("arguments[0].click();", sonraki_buton)
            sayfa_no += 1
            time.sleep(4)
            guvenlik_kontrol_et(tarayici)
        except Exception:
            print("Bütün dergi sayfaları tarandı!")
            break 

    print(f"TOPLAM {len(dergi_linkleri)} ADET DERGİ BULUNDU!\n")
    return dergi_linkleri

# --- 2. VE 3. AŞAMA: SAĞ MENÜ (ARŞİV) DESTEKLİ MAKALE TOPLAYICI ---
def linkleri_topla(tarayici, baslangic_sayfasi):
    makale_linkleri = []
    arsiv_linkleri = [baslangic_sayfasi.rstrip("/")] # Ana sayfayı da listeye alıyoruz

    print(f"Şu anki Dergi Taranıyor: {baslangic_sayfasi}")
    tarayici.get(baslangic_sayfasi)
    time.sleep(3)
    guvenlik_kontrol_et(tarayici)

    # 1. ADIM: Ekranda "Arşiv" veya "Tüm Sayılar" sekmesi varsa önce onu aç
    try:
        arsiv_btn = tarayici.find_element(By.XPATH, "//*[contains(translate(text(), 'ARŞİV', 'arşiv'), 'arşiv') or contains(translate(text(), 'TÜM SAYILAR', 'tüm sayılar'), 'tüm sayılar')]")
        tarayici.execute_script("arguments[0].scrollIntoView();", arsiv_btn)
        time.sleep(1)
        tarayici.execute_script("arguments[0].click();", arsiv_btn)
        time.sleep(2)
    except: pass

    # 2. ADIM: URL kovalama! Sağ menüde (Arşivde) yazan yılları/ciltleri gözünle bul
    butun_linkler = tarayici.find_elements(By.TAG_NAME, "a")
    for eleman in butun_linkler:
        try:
            href = eleman.get_attribute("href")
            text = eleman.text.strip()
            if href and ("acarindex.com" in href or "acarindeks.com" in href):
                temiz_href = href.split("?")[0].rstrip("/")
                
                # Ekranda yazan kelime çok uzun değilse ve içinde yıl, cilt, arşiv geçiyorsa bu Arşiv linkidir!
                if len(text) > 2 and len(text) < 30 and re.search(r'(20[0-2]\d|19\d{2}|cilt|vol|arşiv|archive)', text, re.IGNORECASE):
                    # Linkin sonunun gerçek makale ID'si (-1234) GİBİ BİTMEDİĞİNDEN emin ol
                    if not re.search(r'-\d{3,}$', temiz_href):
                        if temiz_href not in arsiv_linkleri:
                            arsiv_linkleri.append(temiz_href)
        except: pass

    print(f"  -> Sağ Arşiv tarandı. Toplam {len(arsiv_linkleri)} farklı arşiv/yıl sayfası bulundu!")

    # 3. ADIM: Bulunan yılların/arşivlerin içine tek tek gir ve SADECE makaleleri al
    for sira, arsiv_linki in enumerate(arsiv_linkleri, 1):
        if sira > 1: # Ana sayfa zaten açıktı, diğer yıllar için git
            tarayici.get(arsiv_linki)
            time.sleep(2)
            guvenlik_kontrol_et(tarayici)
            
        sayfa_ici_linkler = tarayici.find_elements(By.TAG_NAME, "a")
        sayfadaki_link_sayisi = 0
        
        for eleman in sayfa_ici_linkler:
            try:
                href = eleman.get_attribute("href")
                if href and ("acarindex.com" in href or "acarindeks.com" in href):
                    temiz_href = href.split("?")[0].rstrip("/")
                    
                    if temiz_href == baslangic_sayfasi.rstrip("/") or temiz_href in arsiv_linkleri:
                        continue
                        
                    # İstenmeyen sabit sayfalar
                    yasakli = ["/author/", "/yazar/", "/journals/", "page=", "iletisim", "hakkinda", "login", "register"]
                    if any(kelime in temiz_href.lower() for kelime in yasakli):
                        continue

                    # =====================================================================
                    # ŞAH MAT NOKTASI: URL'nin sonu tire (-) ve ardından gelen en az 3 rakamla
                    # (Yani tam bir makale ID'si ile) bitmek ZORUNDA!
                    # Örnek Uyumlu: .../egitim-ve-toplum-7254
                    # =====================================================================
                    if re.search(r'-\d{3,}$', temiz_href):
                        parcalar = temiz_href.split(".com/")
                        if len(parcalar) > 1 and len(parcalar[1]) > 10:
                            if temiz_href not in makale_linkleri:
                                makale_linkleri.append(temiz_href)
                                sayfadaki_link_sayisi += 1
            except: pass
                
        if sira > 1:
            print(f"    -> Arşiv Yılı [{sira}/{len(arsiv_linkleri)}]: {sayfadaki_link_sayisi} makale alındı.")
        else:
            print(f"    -> Ana Sayfa Vitrini: {sayfadaki_link_sayisi} makale alındı.")

    print(f"\nTARAMA BİTTİ! Tüm arşiv tarandı. Toplam {len(makale_linkleri)} ADET NET MAKALE BULUNDU!\n")
    return makale_linkleri