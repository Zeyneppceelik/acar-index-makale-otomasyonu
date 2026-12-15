# Acar İndex (Makale Otomasyonu)

Acarindex üzerindeki akademik dergileri tarayan, makalelerin künye bilgilerini çıkaran, tam metin PDF'lerini indiren ve tüm sonuçları SQLite veritabanında saklayan bir Python otomasyonu.

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Selenium](https://img.shields.io/badge/Selenium-4-43B02A?logo=selenium&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)

---

## İçindekiler

- [Proje Hakkında](#proje-hakkında)
- [Özellikler](#özellikler)
- [Kullanılan Teknolojiler](#kullanılan-teknolojiler)
- [Sistem Mimarisi](#sistem-mimarisi)
- [Proje Yapısı](#proje-yapısı)
- [Kurulum](#kurulum)
- [Kullanım](#kullanım)
- [Veritabanı Şeması](#veritabanı-şeması)
- [Ekran Görüntüleri](#ekran-görüntüleri)
- [Bilinen Sınırlamalar](#bilinen-sınırlamalar)
- [Gelecekteki Geliştirmeler](#gelecekteki-geliştirmeler)
- [Katkıda Bulunma](#katkıda-bulunma)
- [Lisans](#lisans)

---

## Proje Hakkında

Akademik dizinlerdeki makale bilgilerini elle toplamak; yüzlerce dergi, her derginin yıllara yayılmış arşivi ve her makalenin ayrı sayfası nedeniyle çok zaman alan bir iştir. Bu proje, bu süreci uçtan uca otomatikleştirir.

Program bir Chrome oturumu açar ve şu sırayla çalışır:

1. **Dergileri bulur:** Tüm dergiler sayfasını sayfa sayfa gezerek dergi bağlantılarını toplar.
2. **Arşivleri tarar:** Her derginin arşiv / yıl sayfalarını bulur ve bu sayfalardaki makale bağlantılarını ayıklar.
3. **Makaleleri işler:** Her makale için künye bilgilerini okur, tam metin PDF'ini bulup indirir.
4. **Kaydeder:** Sonucu, işlemin başarılı olup olmadığıyla birlikte SQLite veritabanına yazar.

Daha önce başarıyla kaydedilmiş makaleler atlandığı için yarıda kesilen bir tarama yeniden başlatıldığında kaldığı yerden devam eder. Tüm adımlar hem konsola hem de dönen (rotating) bir log dosyasına yazılır.

## Özellikler

- **Sayfalamalı dergi tarama:** "Sonraki" bağlantısı bulunamayana kadar dergi listesinin tüm sayfalarını gezer.
- **Arşiv keşfi:** Dergi sayfasındaki "Arşiv" / "Tüm Sayılar" bölümünü açar; metninde yıl, cilt veya arşiv ifadesi geçen bağlantıları arşiv sayfası olarak kabul eder.
- **Makale filtresi:** Yazar, iletişim, giriş gibi sabit sayfaları eler; yalnızca sonu makale kimliğiyle (`-1234`) biten adresleri makale olarak alır.
- **Künye çıkarma:** Başlık, yazarlar, yıl, dergi, DOI, ISSN, cilt/sayı, özet ve anahtar kelimeler. Önce `citation_*` meta etiketleri okunur; bulunamazsa sayfa metni üzerinde düzenli ifadelerle aranır.
- **Çok yollu PDF bulma:** Okuma sayfasında sırasıyla `.pdf` bağlantısı, "İndir / Download" bağlantısı ve iframe kaynağı denenir; hiçbiri yoksa ekrandaki indirme butonuna tıklanır.
- **Tekrar kontrolü:** Makale kimliği veritabanında `Başarılı` durumuyla kayıtlıysa makale atlanır.
- **Hata yönetimi:**
  - Site kaynaklı 1105 hatası veren makaleler atlanır.
  - Beklenmeyen hatalardan sonra açık kalan pencereler kapatılır ve 20 saniye beklenir.
  - Doğrulama (CAPTCHA) sayfası tespit edilirse dergi taramasında kullanıcının doğrulamayı çözmesi beklenir.
- **Kontrollü hız:** Her 10 makalede 15 saniye bekleme ve sayfa geçişlerinde kısa bekleme süreleri.
- **Günlükleme:** `INFO / WARNING / ERROR` seviyeleriyle konsol ve `acar_sistem.log` çıktısı (5 MB, 3 yedek).

## Kullanılan Teknolojiler

| Alan | Teknoloji |
|---|---|
| Dil | Python 3 |
| Tarayıcı otomasyonu | Selenium, undetected-chromedriver |
| Tarayıcı | Google Chrome |
| Veritabanı | SQLite (`sqlite3`) |
| Günlükleme | `logging`, `RotatingFileHandler` |
| Metin ayrıştırma | `re`, `urllib.parse` |

## Sistem Mimarisi

![Sistem mimarisi](docs/mimari.png)

## Proje Yapısı

```
acar-index-makale-otomasyonu/
├── main.py            # Giriş noktası: veritabanını hazırlar, tarayıcıyı başlatır, akışı yönetir
├── ayarlar.py         # Chrome tercihleri, indirme klasörü ve veritabanı yolu
├── crawler.py         # Dergi listesi ve arşiv sayfalarının taranması, makale bağlantılarının toplanması
├── indirici.py        # Künye çıkarma, PDF indirme, tekrar kontrolü ve veritabanına kayıt
├── veritabani.py      # akademik_kunye tablosunun oluşturulması ve kayıt ekleme
├── loglama.py         # Konsol ve dosya günlükleme ayarları
├── sql.sql            # akademik_kunye tablosunun SQL tanımı
├── requirements.txt   # Python bağımlılıkları
└── docs/
    ├── mimari.png     # Sistem mimarisi şeması
    └── log.png        # Örnek log çıktısı
```

Çalışma sırasında oluşan `PDF/` klasörü, `hissel.db` veritabanı ve `acar_sistem.log` dosyası `.gitignore` ile depo dışında tutulur.

## Kurulum

### Gereksinimler

- Python 3
- Google Chrome

### Adımlar

1. Depoyu klonlayın:

   ```bash
   git clone https://github.com/Zeyneppceelik/acar-index-makale-otomasyonu.git
   cd acar-index-makale-otomasyonu
   ```

2. (Önerilen) Sanal ortam oluşturun:

   ```bash
   python -m venv .venv

   # Windows
   .venv\Scripts\activate
   # Linux / macOS
   source .venv/bin/activate
   ```

3. Bağımlılıkları yükleyin:

   ```bash
   pip install -r requirements.txt
   ```

4. `main.py` içindeki Chrome sürümünü kendi tarayıcınıza göre ayarlayın. Sürüm numarasını Chrome'da `chrome://version` adresinden öğrenebilirsiniz:

   ```python
   tarayici = uc.Chrome(options=chrome_ayarlarini_al(), version_main=150)  # 150 yerine kendi ana sürümünüz
   ```

## Kullanım

Taramayı başlatmak için:

```bash
python main.py
```

Varsayılan olarak indirilen PDF'ler ve `hissel.db` veritabanı proje klasöründeki `PDF/` klasörüne kaydedilir. Farklı bir klasör kullanmak için `ACAR_INDIRME_KLASORU` ortam değişkenini tanımlayın:

```bash
# Windows (PowerShell)
$env:ACAR_INDIRME_KLASORU = "D:\acar\PDF"
python main.py

# Linux / macOS
ACAR_INDIRME_KLASORU=/veri/acar/PDF python main.py
```

Tarama sırasında doğrulama sayfası çıkarsa konsoldaki yönergeyi izleyin: doğrulamayı tarayıcıda çözüp konsolda `Enter` tuşuna basın.

Toplanan kayıtları incelemek için örnek sorgular:

```sql
-- Başarıyla indirilen makale sayısı
SELECT COUNT(*) FROM akademik_kunye WHERE islem_durumu = 'Başarılı';

-- Dergilere göre makale sayısı
SELECT dergi, COUNT(*) AS adet
FROM akademik_kunye
GROUP BY dergi
ORDER BY adet DESC;
```

## Veritabanı Şeması

Kayıtlar `akademik_kunye` tablosunda tutulur:

| Sütun | Tür | Açıklama |
|---|---|---|
| `id` | INTEGER | Otomatik artan birincil anahtar |
| `baslik` | TEXT | Makale başlığı |
| `yazarlar` | TEXT | Virgülle ayrılmış yazar listesi |
| `yil` | INTEGER | Yayın yılı |
| `dergi` | TEXT | Dergi adı |
| `doi` | TEXT | DOI numarası |
| `issn` | TEXT | ISSN numarası |
| `cilt_sayi` | TEXT | Cilt / sayı bilgisi |
| `ozet` | TEXT | Özet (en fazla 800 karakter) |
| `anahtar_kelimeler` | TEXT | Anahtar kelimeler |
| `link` | TEXT | Makale sayfasının adresi |
| `islem_durumu` | TEXT | `Başarılı` veya `Başarısız` |

Bulunamayan alanlar `Bulunamadı` değeriyle kaydedilir.

## Ekran Görüntüleri

Örnek log çıktısı: daha önce indirilen makalelerin atlanması, 10 makalede bir verilen mola ve site kaynaklı bir hatanın atlanması.

![Log çıktısı](docs/log.png)

> Panel veya arayüz ekran görüntüsü yoktur; uygulama konsol üzerinden çalışır.

## Bilinen Sınırlamalar

- Chrome sürümü `main.py` içinde sabit olarak (`version_main=150`) tanımlıdır.
- PDF'ler indirme klasörüne kaydedilir, ancak dosya adı veritabanındaki kayıtla eşleştirilmez.
- Seçiciler Acarindex'in mevcut sayfa yapısına göre yazılmıştır; site yapısı değişirse güncellenmeleri gerekir.
- Projede otomatik test bulunmamaktadır.

## Gelecekteki Geliştirmeler

- Chrome sürümünün otomatik algılanması
- Belirli dergilerin veya yıl aralığının komut satırı argümanlarıyla seçilebilmesi
- İndirilen PDF'in dosya adının ilgili kayıtla eşleştirilmesi
- `Başarısız` kayıtların ayrı bir komutla yeniden denenmesi
- Sonuçların CSV / Excel olarak dışa aktarılması
- Ayrıştırma fonksiyonları için birim testleri

## Katkıda Bulunma

Katkılarınızı memnuniyetle karşılarım.

1. Depoyu fork'layın.
2. Yeni bir dal oluşturun: `git checkout -b ozellik/yeni-ozellik`
3. Değişikliklerinizi açıklayıcı mesajlarla commit'leyin.
4. Dalınızı gönderin ve bir Pull Request açın.

Hata bildirimleri ve öneriler için [Issues](../../issues) bölümünü kullanabilirsiniz.

## Lisans

Bu depoda henüz bir lisans dosyası bulunmamaktadır. Lisans eklenene kadar tüm hakları saklıdır.

---

> **Not:** Bu araç sitenin yükünü artırmamak için bekleme süreleriyle çalışacak şekilde tasarlanmıştır. Kullanırken hedef sitenin kullanım koşullarına uyulmalıdır. İndirilen makaleler ve veritabanı bu depoya dahil değildir.
