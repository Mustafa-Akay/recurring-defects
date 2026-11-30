# Kararlar

Her satır: tarih · karar · neden.

- 2026-11-26 · Veritabanı PostgreSQL 17 + pgvector · Kayıtlar ve metin vektörleri (embedding) aynı yerde durur; ayrı bir vektör veritabanı gerekmez. AeroBag'den bilinen teknoloji.
- 2026-11-26 · Port 5434, yalnızca `127.0.0.1` · AeroBag 5433'ü kullanıyor; veritabanı dış ağa açılmasın (AeroBag güvenlik bulgusu #2).
- 2026-11-26 · Tek bir `defect_event` tablosu, Spec 2000 Logbook kaydından esinlenen sütunlar · Kaynak (FAA SDR) değişse de analiz kodu değişmesin; bir havayolunun kendi verisi aynı tabloya eşlenebilsin.
- 2026-11-26 · `unique(source, source_ref)` · Aynı dosya iki kez içe alınırsa kayıt sayısı değişmesin (idempotent içe alma).
- 2026-11-26 · `jasc_code` metin (`char(4)`), sayı değil · `0510` gibi kodlar sayıya çevrilince `510` olur ve bölüm bilgisi bozulur.
- 2026-11-26 · `ata_chapter` üretilmiş (generated) sütun · JASC'in ilk iki hanesi her zaman ATA bölümüdür; elle doldurulursa tutarsız kalabilir.
- 2026-11-26 · İki bileşik indeks: (model, jasc, tarih) ve (tescil, jasc, tarih) · İki ana soruya karşılık gelir: filo seviyesinde tekrar ve aynı uçakta tekrar.
- 2026-11-26 · `embedding vector(384)` · Faz 2'de kullanılacak küçük cümle modelleri (ör. all-MiniLM-L6-v2) 384 boyutlu vektör üretir.
- 2026-11-26 · CSV okuma CsvHelper 34 ile, sütunlar başlık adıyla bulunur · Alan içinde tırnak, virgül ve satır kırılımı var; elle `Split(',')` bunları bozar. Sıra yerine ad: FAA sütun eklerse okuyucu bozulmaz.
- 2026-11-26 · Sayı ve tarih açıkça `InvariantCulture` ile, tarih `MM/dd/yyyy` · Bilgisayar Türkçe; Türkçe ayarda ondalık ayıracı virgül ve tarih gün/ay. "06/11/2025" ABD biçiminde 11 Haziran'dır.
- 2026-11-26 · Boş alan -> null, bozuk değer -> satır no ile hata · Bozuk değeri sessizce null yapmak veri sorununu gizler. 2025 dosyasında hiç bozuk değer yok (67.654 kayıt, 0,5 sn).
- 2026-11-26 · Test verisi gerçek dosyadan 4 kayıt; biri yapay (JASC 5210 -> 0510) · 2025'te 0 ile başlayan JASC kodu yok ama başka yıllarda ya da havayolu verisinde olabilir; baştaki sıfırın korunduğunu yine de test ediyoruz.
- 2026-11-26 · İçe alma `insert ... select from unnest(dizi parametreler) on conflict do nothing`, 1000'lik partiler · Her sütun için bir dizi: 1000 kayıt 18 parametreyle tek komutta gider (satır başına parametre olsaydı 18.000). `COPY` daha hızlı ama `on conflict` desteklemez; 68 bin kayıt 5 sn, bize yeter.
- 2026-11-26 · Tüm partiler tek transaction içinde · Yarıda hata olursa tablo yarım kalmaz; ya dosyanın tamamı girer ya hiçbiri.
- 2026-11-26 · Testler ayrı `reliability_test` veritabanında, migration dosyasından kurulur · Testler tabloyu boşaltır; gerçek içe alınmış veriyi silmesinler. Şema migration'dan geldiği için test ile gerçek arasında fark olmaz.
- 2026-11-26 · 2025 SDR içe alma ölçümü: 67.654 kayıt 5,2 sn; aynı dosya ikinci kez: 0 eklenen, 3,6 sn · Idempotent davranış gerçek veride doğrulandı.
- 2026-11-26 · 2020-2025 SDR (6 dosya, 191 MB) içe alındı: 376.325 kayıt, 15.858 uçak, 1.055 model, tablo 236 MB; dosya başına 4-6 sn · Önce kontrol edildi: OperatorControlNumber altı yılın tamamında benzersiz (çakışma 0), bozuk tarih/sayı 0, 0'la başlayan JASC 0. Yani tekillik anahtarı veri kaybettirmiyor.
- 2026-11-26 · CI (GitHub Actions) planda Görev 7'deydi, Görev 3'ten sonra öne alındı · .NET testleri hazır; bundan sonraki her commit otomatik test edilsin. Python testleri (pytest) Görev 5'te aynı workflow'a eklenecek.
- 2026-11-26 · CI'da PostgreSQL servis olarak, yereldekiyle aynı imaj (`pgvector/pgvector:pg17`) · Testler gerçek veritabanına karşı çalışıyor; sahte (mock) veritabanı `on conflict` ve üretilmiş sütun gibi davranışları test edemez.
- 2026-11-26 · `permissions: contents: read` · Workflow depoya yazamasın; ele geçirilen bir adım zarar veremesin (AeroBag bulgusu #7).
- 2026-11-30 · Python 3.14 (planda 3.12; bilgisayarda 3.14 ve 3.15 var) · 3.15 çok yeni; pandas gibi derlenmiş kütüphanelerin hazır paketleri gecikebilir. 3.14 kurulu ve güvenli.
- 2026-11-30 · Bağımlılıklar `analysis/pyproject.toml`'da; notebook ve test araçları ayrı gruplarda (`[dependency-groups]`) · Ana kod yalnızca pandas ve psycopg'ye bağlı kalsın; Jupyter gibi ağır araçlar sadece geliştirirken kurulsun.
- 2026-11-30 · Uçak seviyesinde tekrar: aynı tescil + JASC + tarih tek olay; tekrar = sonraki 1-30 gün içinde yeni olay · Ham kayıtla 30 gün kuralının ürettiği 173.867 çiftin %66'sı aynı gün (tek muayenenin bulguları). Birleştirince 59.691. 30 gün bir parametre; Görev 6'daki etiketli setle ayarlanacak.
- 2026-11-30 · Filo seviyesinde uyarı, grubun kendi geçmişine göre (AC 120-17B) · Operatörler arasında raporlama farkı çok büyük (Southwest NG uçak başına 77 kayıt, MAX 6,7); filolar birbiriyle kıyaslanmaz.
- 2026-11-30 · Model kodu → tip ailesi eşlemesi koda değil CSV tablosuna; `737*`/`737` ve `CL600*` belirsiz sayılır, filo karşılaştırmasından çıkarılır · Model kodu tip değil (Boeing'de müşteri kodu, Airbus'ta motor). Yeni kod çıkınca kod değil tablo değişir.
- 2026-11-30 · Uçak toplam saati 150.000 üstü = bilinmiyor (kayıt silinmez) · 125-150 bin arası 1.831 kayıt, 150-175 bin arası 8; dağılım orada kopuyor. 208 kayıt, en büyüğü 9.989.946.
- 2026-11-30 · Tescilsiz kayıtlar (1.842, %0,5) uçak seviyesindeki analizden çıkarılır · Uçak bilinmeden eşlemek sahte tekrar üretir.
- 2026-11-30 · `how_discovered` şimdilik kullanılmıyor · FAA belgelerinde kod anlamları yok; tahminle karar verilmez. Yine de umut verici: `C` kodunda ATA 53 payı %0, `E`'de %77.
- 2026-11-30 · Metin temizlemede belge referansları silinir (`PER AMM 21-51-00`, `IAW SRM 51-40-02 AND DWG ...`) · Referans arızayı değil kullanılan belgeyi anlatır; alakasız iki onarım aynı standart SRM bölümünü anınca benzerlik modeli onları "aynı" sanar. Referanstan sonra gelen metin korunur (ayrı test var).
- 2026-11-30 · İçinde 5+ rakam olan kelimeler silinir, konumlar korunur · İş kartı/sipariş/personel no (TTG8Q0028B17, 2637747) gürültü; istasyon ve konum (FS586, STGR24L, FR 65) en fazla 4 rakam taşır ve aynı arızayı bulmada gerekli.
- 2026-11-30 · HTML kalıntısı, `[01]` adım işaretleri ve ASCII dışı karakterler silinir · Görev 4 örnekleminde görüldü; metinler İngilizce, ASCII dışı karakterler bozuk kodlama (`Â€“`). Düz yazı `\r\n` için kural yazılmadı: veride 0 kayıt (3.652 kayıtta gerçek satır sonu var, boşluk sadeleştirme hallediyor).
- 2026-11-30 · Kısaltma sözlüğü CSV'de (89 kısaltma), iki anlamlı olanlar (`LT`: left/light) yok · Yanlış açılım, açılmamış kısaltmadan kötü. Aynı kısaltma iki kez tanımlanırsa yükleme hata verir.
- 2026-11-30 · Temizleme işi her seferinde tüm kayıtları yeniden yazar; COPY ile geçici tabloya, tek UPDATE ile ana tabloya · Kural değişince eski sonuç kalmasın. Tek transaction: yarıda durdurulursa tablo değişmez (ilk denemede durdurulunca doğrulandı: 0 kayıt yazılmıştı).
- 2026-11-30 · CI'a Python işi eklendi (setup-python@v7, Python 3.14, `pip install -e . --group dev`) · Temizleme testleri veritabanı istemiyor; servis yok, iş hızlı.
- 2026-11-26 · `.gitattributes` ile test CSV'si `-text` · Git'in satır sonu dönüşümü alan içindeki CRLF'yi değiştirip testi anlamsızlaştırmasın.
