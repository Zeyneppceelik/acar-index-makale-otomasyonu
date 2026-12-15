from selenium.webdriver.common.by import By
import time
import urllib.parse
import re
import sqlite3 
import os
from loglama import log_bilgi, log_uyari, log_hata
from veritabani import makale_kaydet
from ayarlar import DB_YOLU

def guvenlik_kontrol_et(tarayici):
    try:
        time.sleep(3) 
        baslik = tarayici.title.lower()
        if "just a moment" in baslik or "cloudflare" in baslik or "attention" in baslik or "robot" in baslik or "doğrulama" in baslik:
            log_uyari("SİTE GÜVENLİK DUVARI (CAPTCHA) TESPİT EDİLDİ!")
            time.sleep(6)
    except Exception as e:
        pass

# --- ZEKİ HAFIZA (TANI/DIAGNOSTICS MODU) ---
def makale_indirildi_mi(aranan_link):
    baglanti = None
    # Veritabanının dosya yolunu tam olarak belirliyoruz (hata payını sıfırlamak için)
    db_yolu = DB_YOLU  # Yol ayarlar.py içinden tek merkezden alınır
    
    try:
        if not os.path.exists(db_yolu):
            log_uyari(f"Tanı: Veritabanı dosyası fiziksel olarak bulunamadı! İlk çalışma olabilir.")
            return False

        baglanti = sqlite3.connect(db_yolu)
        imlec = baglanti.cursor()
        
        imlec.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
        tablolar = imlec.fetchall()
        
        if not tablolar:
            log_uyari("Tanı: Veritabanında henüz hiç tablo oluşturulmamış! Atlama yapılmıyor.")
            baglanti.close()
            return False
            
        tablo_adi = tablolar[0][0]
        
        # Linkin kimliğini (ID) sök
        id_eslesme = re.search(r'-(\d{2,})/?$', aranan_link)
        
        if id_eslesme:
            makale_id = id_eslesme.group(1)
            sorgu = f"SELECT link FROM {tablo_adi} WHERE link LIKE ? AND islem_durumu = 'Başarılı' LIMIT 1"
            imlec.execute(sorgu, (f"%{makale_id}%",))
            sonuc = imlec.fetchone()
            baglanti.close()
            
            if sonuc:
                return True 
            else:
                log_uyari(f"Tanı: Veritabanında ID '{makale_id}' ile eşleşen Başarılı kayıt BULUNAMADI.")
                return False
        else:
            log_uyari(f"Tanı: Linkten ID sökülemedi, esnek link araması yapılıyor: {aranan_link}")
            temiz_link = aranan_link.rstrip("/")
            sorgu = f"SELECT islem_durumu FROM {tablo_adi} WHERE link LIKE ? AND islem_durumu = 'Başarılı' LIMIT 1"
            imlec.execute(sorgu, (f"%{temiz_link}%",))
            sonuc = imlec.fetchone()
            baglanti.close()
            
            if sonuc: return True
            return False
            
    except Exception as e:
        log_hata(f"Tanı: Hafıza kontrolü sırasında veritabanı okuma hatası!", str(e))
        if baglanti: baglanti.close()
        return False

def makaleleri_indir(tarayici, linkler):
    for sira, link in enumerate(linkler, 1):
        
        # --- HAFIZA KONTROLÜ ---
        if makale_indirildi_mi(link):
            log_bilgi(f"[{sira}/{len(linkler)}] ATLANDI (Zaten İndirilmiş/Veritabanında Var): {link}")
            continue 
            
        log_bilgi(f"[{sira}/{len(linkler)}] İşleniyor: {link}")
        
        if sira % 10 == 0:
            log_bilgi(">>> 10 Makale işlendi! Sistemin nefes alması için 15 saniye mola veriliyor... <<<")
            time.sleep(15)

        islem_durumu = "Başarısız"
        baslik = "Bulunamadı"
        yazarlar = "Bulunamadı"
        yil = 0
        dergi = "Bulunamadı"
        doi = "Bulunamadı"
        issn = "Bulunamadı"
        cilt_sayi_sayfa = "Bulunamadı"
        ozet = "Bulunamadı"
        anahtar_kelimeler = "Bulunamadı"
        
        try:
            tarayici.get(link)
            
            log_bilgi("Sayfanın yüklenmesi için 3 saniye bekleniyor...")
            time.sleep(3)
            
            sayfa_kaynagi = tarayici.page_source.lower()
            sayfa_basligi = tarayici.title.lower()
            if "1105" in sayfa_kaynagi or "1105" in sayfa_basligi or "error 1105" in sayfa_kaynagi:
                log_uyari(f"SİTE KAYNAKLI 1105 HATASI (ÇÖKME)! Bu makale es geçiliyor: {link}")
                continue
            
            guvenlik_kontrol_et(tarayici)
            
            try:
                detay_butonu = tarayici.find_element(By.XPATH, "//*[contains(translate(text(), 'MAKALE DETAYI', 'makale detayı'), 'makale detayı') or contains(text(), 'Özet')]")
                tarayici.execute_script("arguments[0].click();", detay_butonu)
                time.sleep(2) 
            except Exception:
                pass

            sayfa_metni = tarayici.find_element(By.TAG_NAME, "body").text

            try:
                sekme_ismi = tarayici.title
                baslik = sekme_ismi.split(" - ")[0].strip() if " - " in sekme_ismi else sekme_ismi.strip()
            except Exception:
                pass

            try:
                ilk_yazar = tarayici.find_element(By.XPATH, "//a[contains(@href, 'author') or contains(@href, 'yazar')]")
                ust_kutu = ilk_yazar.find_element(By.XPATH, "..")
                gercek_yazarlar = ust_kutu.find_elements(By.XPATH, ".//a[contains(@href, 'author') or contains(@href, 'yazar')]")
                yazarlar = ", ".join([y.text.strip() for y in gercek_yazarlar if y.text.strip()])
            except Exception:
                pass

            try:
                doi = tarayici.find_element(By.XPATH, "//meta[@name='citation_doi']").get_attribute("content")
            except Exception:
                doi_bul = re.search(r'(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)', sayfa_metni)
                if doi_bul:
                    doi = doi_bul.group(1)

            try: 
                issn = tarayici.find_element(By.XPATH, "//meta[@name='citation_issn']").get_attribute("content")
            except Exception:
                issn_bul = re.search(r'(?:e-)?ISSN[\s:]*(\d{4}-\d{3}[\dxX])', sayfa_metni, re.IGNORECASE)
                if issn_bul:
                    issn = issn_bul.group(1)
                else:
                    try:
                        issn_kutusu = tarayici.find_element(By.XPATH, "//*[contains(translate(text(), 'issn', 'ISSN'), 'ISSN')]").text
                        issn_bul_2 = re.search(r'(\d{4}-\d{3}[\dxX])', issn_kutusu)
                        if issn_bul_2:
                            issn = issn_bul_2.group(1)
                    except Exception:
                        pass

            try:
                ozet = tarayici.find_element(By.XPATH, "//meta[@name='citation_abstract']").get_attribute("content")[:800]
            except Exception:
                ozet_bul = re.search(r'(?:Özet|ÖZET|Öz)[\s\n:]+(.*?)(?:Anahtar|Abstract|Giriş|$)', sayfa_metni, re.DOTALL | re.IGNORECASE)
                if ozet_bul and len(ozet_bul.group(1)) > 20:
                    ozet = ozet_bul.group(1).strip()[:800]

            try:
                yil = tarayici.find_element(By.XPATH, "//meta[@name='citation_publication_date']").get_attribute("content")[:4]
            except Exception:
                yil_bul = re.search(r'(20[0-2]\d|19\d{2})', sayfa_metni)
                if yil_bul:
                    yil = yil_bul.group(1)

            try:
                dergi = tarayici.find_element(By.XPATH, "//meta[@name='citation_journal_title']").get_attribute("content")
            except Exception:
                try:
                    dergi_linki = tarayici.find_element(By.XPATH, "//a[contains(@href, '/journals/')]")
                    dergi = dergi_linki.text.strip()
                    if not dergi or len(dergi) < 3:
                        href = dergi_linki.get_attribute("href")
                        dergi_ham = href.split("/journals/")[1].split("/")[0]
                        dergi = " ".join([k.capitalize() for k in dergi_ham.split("-") if not k.isdigit()])
                except Exception:
                    pass

            cilt_bul = re.search(r'(Cilt[\s:]*\d+[\s,]*Sayı[\s:]*\d+)', sayfa_metni, re.IGNORECASE)
            if cilt_bul:
                cilt_sayi_sayfa = cilt_bul.group(1)

            anahtar_bul = re.search(r'(?:Anahtar Kelimeler|Keywords)[\s\n:]+(.*?)(?:\n|$)', sayfa_metni, re.IGNORECASE)
            if anahtar_bul:
                anahtar_kelimeler = anahtar_bul.group(1).strip()

            okuma_sayfasi_linki = None
            
            butun_linkler = tarayici.find_elements(By.TAG_NAME, "a")
            for a in butun_linkler:
                try:
                    metin = a.text.lower()
                    href = a.get_attribute("href")
                    if href and "javascript" not in href.lower():
                        if "pdf" in metin or "tam metin" in metin or "tam-metin" in href.lower() or "pdf" in href.lower():
                            okuma_sayfasi_linki = href
                            break
                except Exception:
                    continue

            if okuma_sayfasi_linki:
                log_bilgi(f"Okuma sayfası açılıyor... ({okuma_sayfasi_linki[:50]}...)")
                tarayici.get(okuma_sayfasi_linki)
                guvenlik_kontrol_et(tarayici)
                time.sleep(3) 
                
                gercek_pdf_linki = None
                sayfa_linkleri = tarayici.find_elements(By.TAG_NAME, "a")
                
                for a in sayfa_linkleri:
                    try:
                        href = a.get_attribute("href")
                        if href and ".pdf" in href.lower():
                            gercek_pdf_linki = href
                            break
                    except Exception:
                        pass
                
                if not gercek_pdf_linki:
                    for a in sayfa_linkleri:
                        try:
                            metin = a.text.lower()
                            if "indir" in metin or "download" in metin:
                                gercek_pdf_linki = a.get_attribute("href")
                                break
                        except Exception:
                            pass
                            
                if not gercek_pdf_linki:
                    iframes = tarayici.find_elements(By.TAG_NAME, "iframe")
                    for frame in iframes:
                        try:
                            src = frame.get_attribute("src")
                            if src and "file=" in src:
                                gercek_pdf_linki = urllib.parse.unquote(src.split("file=")[1].split("&")[0])
                                break
                            elif src and ".pdf" in src.lower():
                                gercek_pdf_linki = src
                                break
                        except Exception:
                            pass

                if gercek_pdf_linki:
                    log_bilgi("GERÇEK indirme dosyası bulundu! İndiriliyor...")
                    tarayici.get(gercek_pdf_linki)
                    time.sleep(5) 
                    islem_durumu = "Başarılı"
                else:
                    try:
                        indir_butonu = tarayici.find_element(By.XPATH, "//*[contains(translate(text(), 'İNDİR', 'indir'), 'indir') or contains(translate(text(), 'DOWNLOAD', 'download'), 'download')]")
                        log_bilgi("Ekrandaki İNDİR butonuna basıldı! İndiriliyor...")
                        tarayici.execute_script("arguments[0].click();", indir_butonu)
                        time.sleep(5) 
                        islem_durumu = "Başarılı"
                    except Exception:
                        log_uyari(f"Okuma sayfası açıldı ama içindeki asıl İNDİR butonu bulunamadı! Link: {link}")
            else:
                log_uyari(f"Bu makalenin PDF okuma sayfasına (mavi butona) ulaşılamadı! Link: {link}")

            while len(tarayici.window_handles) > 1:
                tarayici.switch_to.window(tarayici.window_handles[-1])
                tarayici.close()
                time.sleep(0.5)
            
            tarayici.switch_to.window(tarayici.window_handles[0])
                
        except Exception as e:
            log_hata(f"Makale işlenirken beklenmeyen bir hata çıktı! Link: {link}", str(e))
            if len(tarayici.window_handles) > 1:
                try:
                    tarayici.close()
                    tarayici.switch_to.window(tarayici.window_handles[0])
                except: pass
            
            log_uyari("Sistemin hataları temizleyip toparlanması için 20 saniye bekleniyor...")
            time.sleep(20)
                
        # --- VERİTABANINA KAYIT ---
        try:
            veriler = (baslik, yazarlar, yil, dergi, doi, issn, cilt_sayi_sayfa, ozet, anahtar_kelimeler, link, islem_durumu)
            makale_kaydet(veriler)
            # log_bilgi(f"Makale '{baslik}' verileri başarıyla ayıklandı ve hissel.db veritabanına işlendi! Durum: {islem_durumu}")
        except Exception as db_err:
            log_hata(f"Veritabanına kayıt sırasında hata oluştu! Makale: {baslik}", str(db_err))