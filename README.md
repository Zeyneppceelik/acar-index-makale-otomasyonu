# Acar İndex (Makale Otomasyonu)

Acarindex'teki akademik dergileri arşivleriyle birlikte tarayan, her makalenin künye bilgilerini çıkaran, tam metin PDF'ini indiren ve sonuçları SQLite veritabanında saklayan Python otomasyonu.

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Selenium](https://img.shields.io/badge/Selenium-4-43B02A?logo=selenium&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)

<p align="center">
  <img src="docs/veritabani.png" alt="hissel.db içindeki akademik_kunye tablosu" width="100%">
  <br>
  <sub>Bir deneme çalıştırmasında oluşan veritabanından ilk kayıtlar</sub>
</p>

---

## İçindekiler

- [Proje Hakkında](#proje-hakkında)
- [Amaç ve Çözülen Problem](#amaç-ve-çözülen-problem)
- [Özellikler](#özellikler)
- [Kullanılan Teknolojiler](#kullanılan-teknolojiler)
- [Sistem Mimarisi](#sistem-mimarisi)
- [Çalışma Akışı](#çalışma-akışı)
- [Proje Klasör Yapısı](#proje-klasör-yapısı)
- [Kurulum ve Gereksinimler](#kurulum-ve-gereksinimler)
- [Kullanım](#kullanım)
- [Örnek Terminal Çıktısı](#örnek-terminal-çıktısı)
- [Veritabanı Şeması](#veritabanı-şeması)
- [Proje Çıktıları](#proje-çıktıları)
- [Ekran Görüntüleri](#ekran-görüntüleri)
- [Hata Yönetimi ve Tekrar Kontrolü](#hata-yönetimi-ve-tekrar-kontrolü)
- [Bilinen Sınırlamalar](#bilinen-sınırlamalar)
- [Gelecekteki Geliştirmeler](#gelecekteki-geliştirmeler)
- [Katkıda Bulunma](#katkıda-bulunma)
- [Lisans](#lisans)

---

## Proje Hakkında

Program bir Chrome oturumu açar, Acarindex'teki dergi listesinden başlayarak her derginin arşiv sayfalarına iner ve bulduğu makaleleri tek tek işler. Her makale için başlık, yazar, yıl, dergi, DOI, ISSN, cilt/sayı, özet ve anahtar kelime bilgilerini okur; makalenin tam metin PDF'ini indirir ve sonucu `akademik_kunye` tablosuna yazar.

Kod altı modüle ayrılmıştır: tarama (`crawler.py`), indirme ve künye çıkarma (`indirici.py`), veritabanı (`veritabani.py`), günlükleme (`loglama.py`), ayarlar (`ayarlar.py`) ve bunları sırayla çalıştıran ana akış (`main.py`).

## Amaç ve Çözülen Problem

Bir dizindeki makaleleri elle toplamak; yüzlerce dergi, her derginin yıllara yayılmış arşivi ve her makalenin ayrı bir sayfası olduğu için uzun ve hataya açık bir iştir. Bu proje bu işi otomatikleştirir ve sonucu sorgulanabilir bir veritabanına dönüştürür.

Uzun süren taramalarda bağlantı kopması ya da site hatası kaçınılmazdır. Bu nedenle program, başarıyla kaydedilmiş makaleleri hatırlar ve yeniden başlatıldığında onları atlayarak kaldığı yerden devam eder.

## Özellikler

- **Sayfalamalı dergi tarama:** "Sonraki" bağlantısı bulunamayana kadar dergi listesinin tüm sayfalarını gezer.
- **Arşiv keşfi:** Dergi sayfasındaki "Arşiv" / "Tüm Sayılar" bölümünü açar; metninde yıl, cilt, vol veya arşiv ifadesi geçen kısa bağlantıları arşiv sayfası olarak kabul eder.
- **Makale filtresi:** Yazar, iletişim, hakkında, giriş ve kayıt sayfalarını eler; yalnızca sonu makale kimliğiyle (`-1234` gibi) biten adresleri makale olarak alır.
- **Künye çıkarma:** Önce sayfadaki `citation_*` meta etiketlerini okur, bulamazsa sayfa metninde düzenli ifadelerle arar.
- **Çok aşamalı PDF bulma:** Doğrudan `.pdf` bağlantısı, "İndir / Download" bağlantısı, iframe kaynağı ve son olarak ekrandaki indirme butonu sırasıyla denenir.
- **Tekrar kontrolü:** Makale kimliği veritabanında `Başarılı` olarak kayıtlıysa makale işlenmeden atlanır.
- **Kontrollü hız:** Sayfa geçişlerinde 1–5 saniyelik beklemeler ve her 10 makalede 15 saniyelik mola.
- **Günlükleme:** İndirme sürecindeki her adım `INFO`, `WARNING` ve `ERROR` seviyeleriyle hem konsola hem de dönen bir log dosyasına yazılır.

## Kullanılan Teknolojiler

| Alan | Teknoloji | Projedeki kullanımı |
|---|---|---|
| Dil | Python 3 | Tüm modüller |
| Tarayıcı otomasyonu | Selenium | Eleman bulma, XPath sorguları, JavaScript ile tıklama |
| Sürücü | undetected-chromedriver | Chrome oturumunun başlatılması (`uc.Chrome`) |
| Tarayıcı | Google Chrome | Sayfaların açılması ve PDF indirme |
| Veritabanı | SQLite (`sqlite3`) | `akademik_kunye` tablosu |
| Günlükleme | `logging`, `RotatingFileHandler` | Konsol ve dosya logları |
| Metin ayrıştırma | `re`, `urllib.parse` | Künye alanlarının, makale kimliğinin ve iframe içindeki PDF adresinin çıkarılması |

## Sistem Mimarisi

Modüllerin birbirine ve dış kaynaklara nasıl bağlandığını gösterir.

```mermaid
flowchart LR
    subgraph kaynak["Kaynak"]
        A[(Acarindex)]
    end

    subgraph uygulama["Uygulama"]
        M[main.py<br/>ana akış]
        S[ayarlar.py<br/>Chrome tercihleri, yollar]
        C[crawler.py<br/>dergi ve arşiv tarama]
        I[indirici.py<br/>künye + PDF]
        V[veritabani.py<br/>tablo ve kayıt]
        L[loglama.py<br/>log ayarları]
    end

    subgraph ciktilar["Çıktılar"]
        DB[(hissel.db)]
        P[/PDF klasörü/]
        G[/acar_sistem.log/]
    end

    M --> S
    M --> C
    M --> I
    M --> V
    C <-->|Selenium| A
    I <-->|Selenium| A
    I --> V
    V --> DB
    I -->|tekrar kontrolü| DB
    I --> P
    I --> L
    L --> G
```

<p align="center">
  <img src="docs/mimari.png" alt="Sistem mimarisi" width="70%">
</p>

## Çalışma Akışı

Tek bir makalenin işlenirken izlediği karar adımlarını gösterir.

```mermaid
flowchart TD
    A[Makale bağlantısı] --> B{Veritabanında<br/>Başarılı kaydı var mı?}
    B -- Evet --> B1[ATLANDI olarak logla] --> Z[Sonraki makale]
    B -- Hayır --> C[Makale sayfasını aç]
    C --> D{Sayfada 1105 hatası var mı?}
    D -- Evet --> D1[Uyarı logla, kayıt yapmadan geç] --> Z
    D -- Hayır --> E[Künye bilgilerini çıkar<br/>meta etiketleri → regex]
    E --> F{PDF / tam metin<br/>bağlantısı bulundu mu?}
    F -- Hayır --> F1[Durum: Başarısız]
    F -- Evet --> G[Okuma sayfasını aç]
    G --> H{.pdf bağlantısı, İndir bağlantısı,<br/>iframe veya indirme butonu}
    H -- Bulundu --> H1[İndir · Durum: Başarılı]
    H -- Bulunamadı --> F1
    H1 --> K[(akademik_kunye tablosuna yaz)]
    F1 --> K
    K --> Z
```

### Modüllerin görevleri

| Dosya | Görev |
|---|---|
| `main.py` | Veritabanını hazırlar, Chrome'u başlatır, dergileri sırayla gezip her dergi için makale toplama ve indirme adımlarını çağırır. |
| `ayarlar.py` | İndirme klasörünü ve veritabanı yolunu belirler; Chrome'un PDF'leri soru sormadan bu klasöre indirmesini ayarlar. |
| `crawler.py` | `dergi_linklerini_topla` ile dergi listesini, `linkleri_topla` ile bir derginin arşiv sayfalarındaki makale bağlantılarını toplar. |
| `indirici.py` | `makale_indirildi_mi` ile tekrar kontrolü yapar; `makaleleri_indir` ile künye çıkarır, PDF'i indirir ve sonucu kaydeder. |
| `veritabani.py` | `akademik_kunye` tablosunu oluşturur, `makale_kaydet` ile parametreli `INSERT` yapar. |
| `loglama.py` | `AcarScraper` logger'ını, dosya ve konsol çıktılarını yapılandırır. |
| `sql.sql` | Tablonun SQL tanımı (`veritabani.py` ile aynı yapı). |

### Künye çıkarma yöntemi

| Alan | Öncelikli kaynak | Yedek yöntem |
|---|---|---|
| Başlık | Sekme başlığı (` - ` öncesi) | — |
| Yazarlar | `author` / `yazar` içeren bağlantılar | — |
| DOI | `citation_doi` | `10.xxxx/...` deseni |
| ISSN | `citation_issn` | `ISSN: 1234-567X` deseni, ardından ISSN içeren eleman |
| Özet | `citation_abstract` (ilk 800 karakter) | "Özet / Öz" ile "Anahtar / Abstract / Giriş" arasındaki metin |
| Yıl | `citation_publication_date` | Sayfadaki ilk 19xx / 20xx yılı |
| Dergi | `citation_journal_title` | `/journals/` bağlantısının metni veya adresi |
| Cilt / Sayı | `Cilt: X Sayı: Y` deseni | — |
| Anahtar kelimeler | "Anahtar Kelimeler / Keywords" satırı | — |

## Proje Klasör Yapısı

```text
acar-index-makale-otomasyonu/
├── main.py              # Giriş noktası ve ana akış
├── ayarlar.py           # İndirme klasörü, veritabanı yolu, Chrome tercihleri
├── crawler.py           # Dergi listesi ve arşiv taraması
├── indirici.py          # Tekrar kontrolü, künye çıkarma, PDF indirme, kayıt
├── veritabani.py        # Tablo oluşturma ve kayıt ekleme
├── loglama.py           # Konsol ve dosya günlükleme
├── sql.sql              # akademik_kunye tablosunun SQL tanımı
├── requirements.txt     # Python bağımlılıkları
├── .gitignore
└── docs/
    ├── mimari.png       # Sistem mimarisi şeması
    ├── log.png          # Log dosyasından ekran görüntüsü
    ├── veritabani.png   # Veritabanı tablosu görünümü
    └── pdf-klasoru.png  # İndirilen PDF klasörü görünümü
```

## Kurulum ve Gereksinimler

### Gereksinimler

- Python 3
- Google Chrome
- `requirements.txt` içindeki paketler: `selenium`, `undetected-chromedriver`

### Adımlar

**1. Depoyu klonlayın**

```bash
git clone https://github.com/Zeyneppceelik/acar-index-makale-otomasyonu.git
cd acar-index-makale-otomasyonu
```

**2. Sanal ortam oluşturun (önerilir)**

```powershell
# Windows
python -m venv .venv
.venv\Scripts\activate
```

```bash
# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
```

**3. Bağımlılıkları yükleyin**

```bash
pip install -r requirements.txt
```

**4. Chrome sürümünü ayarlayın**

`main.py` içinde Chrome'un ana sürümü sabit olarak yazılıdır. Kendi sürümünüzü Chrome'da `chrome://version` adresinden öğrenip bu değeri güncelleyin:

```python
tarayici = uc.Chrome(options=chrome_ayarlarini_al(), version_main=150)  # 150 → kendi ana sürümünüz
```

## Kullanım

Taramayı başlatmak için:

```bash
python main.py
```

Program dergi listesinden başlar ve tüm dergileri sırayla işler. Bir doğrulama (CAPTCHA) sayfası çıkarsa dergi taraması durur; doğrulamayı tarayıcıda çözüp konsolda `Enter` tuşuna basmanız gerekir.

### İndirme klasörünü değiştirme

PDF'ler ve `hissel.db` varsayılan olarak proje içindeki `PDF/` klasörüne kaydedilir. Farklı bir klasör için `ACAR_INDIRME_KLASORU` ortam değişkenini kullanın:

```powershell
# Windows (PowerShell)
$env:ACAR_INDIRME_KLASORU = "D:\acar\PDF"
python main.py
```

```bash
# Linux / macOS
ACAR_INDIRME_KLASORU=/veri/acar/PDF python main.py
```

Bu, kodda bulunan tek yapılandırma seçeneğidir. Başlangıç sayfası (`TUM_DERGILER_SAYFASI`) ve bekleme süreleri doğrudan kod içinde tanımlıdır.

### Sonuçları sorgulama

```sql
-- Başarıyla indirilen makale sayısı
SELECT COUNT(*) FROM akademik_kunye WHERE islem_durumu = 'Başarılı';

-- Dergilere göre makale sayısı
SELECT dergi, COUNT(*) AS adet
FROM akademik_kunye
GROUP BY dergi
ORDER BY adet DESC;

-- PDF'i indirilemeyen makaleler
SELECT baslik, link FROM akademik_kunye WHERE islem_durumu = 'Başarısız';
```

## Örnek Terminal Çıktısı

`acar_sistem.log` dosyasından alınmış gerçek satırlar (bağlantılar kısaltıldı):

```text
[2026-07-30 12:38:04] [INFO]: [39/106] ATLANDI (Zaten İndirilmiş/Veritabanında Var): https://www.acarindex.com/...
[2026-07-30 12:38:04] [WARNING]: Tanı: Veritabanında ID '504973' ile eşleşen Başarılı kayıt BULUNAMADI.
[2026-07-30 12:38:04] [INFO]: [40/106] İşleniyor: https://www.acarindex.com/...-504973
[2026-07-30 12:38:04] [INFO]: >>> 10 Makale işlendi! Sistemin nefes alması için 15 saniye mola veriliyor... <<<
[2026-07-30 12:38:19] [INFO]: Sayfanın yüklenmesi için 3 saniye bekleniyor...
[2026-07-30 12:38:22] [WARNING]: SİTE KAYNAKLI 1105 HATASI (ÇÖKME)! Bu makale es geçiliyor: https://www.acarindex.com/...
[2026-07-30 12:38:22] [INFO]: [41/106] ATLANDI (Zaten İndirilmiş/Veritabanında Var): https://www.acarindex.com/...
```

Dergi taraması aşamasındaki mesajlar (`Dergi Listesi Sayfa 1 taranıyor...`, `TOPLAM N ADET DERGİ BULUNDU!` gibi) `print` ile yalnızca konsola yazılır; log dosyasına düşmez.

## Veritabanı Şeması

Kayıtlar `hissel.db` içindeki `akademik_kunye` tablosunda tutulur.

| Sütun | Tür | Açıklama |
|---|---|---|
| `id` | `INTEGER` | Otomatik artan birincil anahtar |
| `baslik` | `TEXT` | Makale başlığı (sekme başlığından) |
| `yazarlar` | `TEXT` | Virgülle ayrılmış yazar listesi |
| `yil` | `INTEGER` | Yayın yılı |
| `dergi` | `TEXT` | Dergi adı |
| `doi` | `TEXT` | DOI numarası |
| `issn` | `TEXT` | ISSN numarası |
| `cilt_sayi` | `TEXT` | Cilt / sayı bilgisi |
| `ozet` | `TEXT` | Özet, en fazla 800 karakter |
| `anahtar_kelimeler` | `TEXT` | Anahtar kelimeler |
| `link` | `TEXT` | Makale sayfasının adresi |
| `islem_durumu` | `TEXT` | `Başarılı` veya `Başarısız` |

Bulunamayan alanlar `Bulunamadı` değeriyle, bulunamayan yıl ise `0` olarak kaydedilir.

**Başarılı / Başarısız kaydı:** PDF bağlantısına gidildiğinde veya indirme butonuna tıklandığında durum `Başarılı` olur. PDF okuma sayfasına ya da indirme bağlantısına ulaşılamazsa, veya işlem sırasında beklenmeyen bir hata oluşursa kayıt `Başarısız` olarak eklenir. Site kaynaklı 1105 hatası veren makaleler ise hiç kaydedilmez.

## Proje Çıktıları

| Çıktı | Konum | Ne işe yarar |
|---|---|---|
| Makale PDF'leri | `PDF/` (veya `ACAR_INDIRME_KLASORU`) | Makalelerin tam metinleri; metin madenciliği gibi sonraki analizlerde kullanılabilir. |
| `hissel.db` | İndirme klasörü | Künye bilgileri ve işlem durumları; SQL ile sorgulanabilir ve tekrar kontrolü için kullanılır. |
| `acar_sistem.log` | Proje klasörü | İndirme sürecinin zaman damgalı kaydı; hangi makalenin atlandığı, hangi uyarının neden verildiği buradan izlenir. |

Bir deneme çalıştırmasında iki dergiden (*19 Mayıs Sosyal Bilimler Dergisi* ve *21. Yüzyılda Fen ve Teknik*) 146 makale `Başarılı` olarak kaydedildi ve 146 PDF indirildi. Bu çıktılar depoya dahil değildir.

## Ekran Görüntüleri

### Log dosyası

Önceden indirilen makalelerin atlanması, 10 makalede bir verilen mola ve site kaynaklı hatanın atlanması:

![acar_sistem.log](docs/log.png)

### Veritabanı

`akademik_kunye` tablosundan ilk kayıtlar. Başlıkların başındaki `[PDF]` ifadesi sekme başlığından geldiği gibi kaydedilmiştir (bkz. [Bilinen Sınırlamalar](#bilinen-sınırlamalar)).

![hissel.db](docs/veritabani.png)

### İndirilen PDF'ler

![PDF klasörü](docs/pdf-klasoru.png)

> **Eklenecek:** Programın çalışırken açtığı Chrome penceresinin ve konsol çıktısının ekran görüntüsü henüz yok. Eklendiğinde `docs/` klasörüne konup bu bölüme bağlanabilir.

## Hata Yönetimi ve Tekrar Kontrolü

### Tekrar kontrolü

`makale_indirildi_mi` fonksiyonu her makaleden önce çalışır:

1. Veritabanı dosyası veya tablo yoksa (ilk çalıştırma) kontrol yapılmadan devam edilir.
2. Adresin sonundaki makale kimliği (`-504973` gibi) düzenli ifadeyle ayrılır.
3. `link` sütununda bu kimliği içeren ve `islem_durumu = 'Başarılı'` olan bir kayıt aranır.
4. Kayıt varsa makale `ATLANDI` mesajıyla geçilir; yoksa `WARNING` seviyesinde bir tanı mesajı yazılıp makale işlenir.

Kimlik ayrılamazsa adresin tamamıyla aynı arama yapılır. Yalnızca `Başarılı` kayıtlar dikkate alındığı için `Başarısız` makaleler sonraki çalıştırmada yeniden denenir.

### Hata yönetimi

| Durum | Davranış |
|---|---|
| Doğrulama (CAPTCHA) sayfası, dergi taraması sırasında | Program durur, kullanıcı doğrulamayı çözüp `Enter`'a basana kadar bekler. |
| Doğrulama sayfası, makale indirme sırasında | `WARNING` loglanır, 6 saniye beklenir. |
| Site kaynaklı 1105 hatası | `WARNING` loglanır, makale kaydedilmeden atlanır. |
| PDF bağlantısı veya indirme butonu bulunamaması | `WARNING` loglanır, kayıt `Başarısız` olarak eklenir. |
| Beklenmeyen hata | `ERROR` loglanır, açık kalan sekmeler kapatılır, 20 saniye beklenir, kayıt `Başarısız` olarak eklenir. |
| Veritabanına yazma hatası | `ERROR` loglanır, sonraki makaleye geçilir. |

Her makaleden sonra açılan ek sekmeler kapatılıp ana sekmeye dönülür.

### Günlükleme

`loglama.py`, `AcarScraper` adlı bir logger tanımlar:

- **Format:** `[YYYY-MM-DD HH:MM:SS] [SEVİYE]: mesaj`
- **Dosya:** `acar_sistem.log`, UTF-8, 5 MB'a ulaşınca döner, 3 yedek tutulur.
- **Konsol:** Aynı mesajlar ekrana da yazılır.
- Kod içinde `log_bilgi`, `log_uyari` ve `log_hata` yardımcı fonksiyonları kullanılır.

## Bilinen Sınırlamalar

- **Sabit Chrome sürümü:** `main.py` içinde `version_main=150` olarak yazılıdır; farklı sürümlerde elle güncellenmesi gerekir.
- **Başlık biçimi:** Başlık sekme adından alındığı için kayıtlarda `[PDF] ... | [PDF]` gibi ekler kalabiliyor.
- **Eksik alanlar:** DOI ve özet her sayfada bulunamıyor. Deneme verisinde 146 kaydın 116'sında DOI, 107'sinde özet `Bulunamadı` olarak kaldı. Yedek düzenli ifade bazen özet yerine sayfadaki başka bir metni yakalayabiliyor.
- **PDF eşleştirme:** PDF'ler sitenin verdiği adla (`acarindex-<rastgele-kod>.pdf`) kaydedilir ve veritabanındaki kayıtla eşleştirilmez. Aynı dosya bazen ikinci kez indirilip `(1)` ekiyle kaydediliyor.
- **İndirme doğrulaması:** `Başarılı` durumu, dosyanın diske tamamen indiğini kontrol etmeden, indirme bağlantısına gidildiğinde veya butona tıklandığında verilir.
- **Mola sayacı:** 15 saniyelik mola, atlanan makaleler dahil sıra numarası 10'un katı olan makale işlenirken tetiklenir.
- **Site yapısına bağımlılık:** Seçiciler Acarindex'in mevcut sayfa yapısına göre yazılmıştır.
- **Test yok:** Projede otomatik test bulunmamaktadır.

## Gelecekteki Geliştirmeler

Aşağıdakiler henüz projede **bulunmayan**, eklenmesi planlanabilecek özelliklerdir:

- Chrome sürümünün otomatik algılanması
- İndirilen PDF'lerin veritabanındaki kayıtlarla eşleştirilmesi (dosya adı sütunu)
- Belirli dergilerin veya yıl aralığının komut satırı argümanlarıyla seçilebilmesi
- `Başarısız` kayıtların ayrı bir komutla yeniden denenmesi
- Sonuçların CSV ve Excel olarak dışa aktarılması
- Ayrıştırma fonksiyonları için otomatik testler

## Katkıda Bulunma

Katkılara açığım. Bir hata bulursanız veya öneriniz varsa [Issues](../../issues) bölümünden bildirebilirsiniz.

1. Depoyu fork'layın.
2. Yeni bir dal oluşturun: `git checkout -b ozellik/yeni-ozellik`
3. Değişikliklerinizi açıklayıcı mesajlarla commit'leyin.
4. Dalınızı gönderip bir Pull Request açın.

## Lisans

Bu depoda henüz bir lisans dosyası bulunmamaktadır. Lisans eklenene kadar tüm hakları saklıdır.

---

> Program sitenin yükünü artırmamak için bekleme süreleriyle çalışacak şekilde tasarlanmıştır. Kullanırken hedef sitenin kullanım koşullarına uyulmalıdır.
