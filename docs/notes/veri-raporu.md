# Veri keşif raporu (Görev 4)

Veri: FAA SDR 2020-2025, 376.325 kayıt, 15.858 uçak, 1.055 model kodu.
Sorgular ve tablolar: `analysis/notebooks/01_kesif.ipynb` (Bulgu 1-4).
Tarih: 30 Kasım 2026.

---

## 1. Özet: beş cümle

1. **Rapor sayısı arıza oranı değildir.** Gövde (ATA 53) verinin %38'i, çünkü gövde hasarı ağır bakımda aranıp bulunuyor ve raporlanması zorunlu (14 CFR 121.703); arızalı olduğu için değil.
2. **"30 gün içinde aynı uçakta aynı JASC" kuralı olduğu gibi kullanılamaz.** Ürettiği çiftlerin %66'sı aynı güne ait: tek muayenenin birden çok bulgusu, tekrar değil.
3. **Aynı arıza farklı kelimelerle yazılıyor** (TOILET / LAVATORY) ve **JASC kodu her zaman tutarlı değil** (aynı kapı servisi 2560 ve 5210). Yani hem JASC'e hem metne bakmak gerekiyor.
4. **Model kodları doğrudan tip değil.** Boeing kodunun sonu müşteri kodu, Airbus'ta motor seçeneği. Bir eşleme tablosu gerekiyor; bazı kodlar (`737*`, `737`) belirsiz.
5. **Alanlar büyük ölçüde dolu ama temiz değil:** tescil %99,5 dolu; uçak saatinde 208 imkânsız değer var (en büyüğü 9.989.946 saat).

---

## 2. Karar: "tekrar" tanımı

Tasarım belgesindeki tanım iki seviyeliydi. Veriye bakınca şöyle kesinleşti:

### 2a. Uçak seviyesi (aynı uçakta tekrar)

> **Olay** = aynı tescil + aynı JASC + aynı tarih. Aynı gün aynı uçakta aynı JASC'le açılan tüm kayıtlar **tek olay** sayılır.
> **Tekrar** = aynı tescil + aynı JASC için, bir olaydan sonraki **1-30 gün** içinde yeni bir olay.
> Faz 2'de buna "aynı anlam kümesi" şartı eklenecek (aynı JASC altında farklı arızaları ayırmak için).

**Neden:**

| | Ardışık çift (≤ 30 gün) |
|---|---|
| Ham kayıtlarla | 173.867 |
| Aynı gün birleştirilince | 59.691 (**-%66**) |

Tescilli 374.483 kayıt 260.307 olaya iniyor. Birleştirme yapılmasaydı uyarıların en az üçte ikisi sahte olurdu (alarm yorgunluğu).

**Bilinen sınır:** C-check 1-2 hafta, D-check haftalarca sürer. "1-7 gün" aralığındaki 41.289 çiftin bir kısmı hâlâ aynı bakımın bulguları olabilir. Bunu kural yazarak değil, **ölçerek** çözeceğiz: Görev 6'daki etiketli set, 1-7 gün çiftlerinin ne kadarının gerçek tekrar olduğunu gösterecek. Oran düşükse alt sınır 7 güne çekilecek.

**30 gün neden?** Tasarım belgesindeki başlangıç değeri; AC 120-17B sabit bir süre vermiyor, havayolu kendisi seçiyor. Bu bir parametre (kodda sabit değil, ayar), etiketli setle ayarlanacak.

### 2b. Filo seviyesi (aynı tipte tekrar)

> **Grup** = tip ailesi + JASC + anlam kümesi (Faz 2).
> **Uyarı** = grubun aylık olay sayısı, **kendi geçmişinden** hesaplanan uyarı seviyesini (ortalama + k·standart sapma, AC 120-17B) aşınca.

**Neden kendi geçmişi:** Bulgu 1 gösterdi ki operatörler ve filolar arasında raporlama farkı çok büyük. Southwest 737NG uçak başına 77 kayıt, 737 MAX 6,7 kayıt üretiyor (yaş, veri penceresindeki süre ve raporlama kültürü farkı). Bir filoyu başka bir filoyla kıyaslamak yanıltır; kendisiyle kıyaslamak yanıltmaz.

**Bilinen sınır:** SDR'de filonun uçuş saati yok, bu yüzden "1000 uçuş saatinde arıza" oranı hesaplanamıyor (gerçek güvenilirlik programlarının kullandığı ölçü). Payda olarak "o ay rapor veren uçak sayısı" kullanılacak. Bir havayolunun kendi verisinde uçuş saati bulunur (Spec 2000 "Aircraft Hours and Landings" kaydı).

---

## 3. Karar: tip ailesi eşlemesi

Model kodu SDR'de serbest bir koddur. Kurallar:

| Kod örneği | Aile | Kural |
|---|---|---|
| `7377H4`, `7378H4`, `737823`, `737824`, `737832`, `737890`, `737990ER`, `737900ER`, `7377BD` | **B737NG** | Boeing: `737` + varyant hanesi (7/8/9) + 2 karakter müşteri kodu (H4 = Southwest, 23 = American) |
| `7378`, `7379` (müşteri kodu yok) | **B737MAX** | Medyan uçak saatiyle doğrulandı: `7378` 9.794 saat (7378H4'te 26.986), `7379` 5.412 saat ve ilk kaydı Mart 2021 (737-900ER'lerde ~29.000). İkisi de yeni filo |
| `A319112`, `A320232`, `A321231`... ve `A320*` | **A320 ailesi** | Airbus: son haneler motor seçeneği. `A320*` belirsiz ama ailesi belli |
| `CL6002B19` / `CL6002C10` / `CL6002D24` | **CRJ200 / CRJ700 / CRJ900** | Bombardier seri kodu |
| `ERJ170200LR` | **E175** | |
| `EMB145LR` | **ERJ145** | |
| `A300F4622R`, `A300*` | **A300** | |
| `MD11F`, `757232`, `717200` | MD11, B757, B717 | |

**Kapsam:** Kayıt sayısına göre ilk 25 model kodu verinin %58,3'ü. Eşleme tablosu önce bunları (ve sık geçen `*`'lı kodları) kapsayacak. Uzun kuyruk ham model koduyla kalacak; filo seviyesindeki analiz zaten en büyük ~5 aileye odaklanıyor (tasarım belgesi).

**Belirsiz kodlar:**

| Kod | Kayıt | Karar |
|---|---|---|
| `737*` + `737` | 7.250 | Aile: **B737 (alt tip bilinmiyor)**. Uçak seviyesindeki analizde kullanılır (tescil yeterli); filo seviyesindeki NG/MAX karşılaştırmasından çıkarılır |
| `CL600*` | 1.678 | Aynı kod CRJ yolcu uçağı ve Challenger iş jeti olabilir. **Belirsiz**, filo analizinden çıkarılır |
| `A320*`, `A300*` | 1.707 / 3.347 | Aile belli, kullanılır |

**Sonraki iyileştirme:** Belirsiz kodlu bir tescil başka kayıtlarda açık bir kodla geçiyorsa, aileyi oradan doldurmak mümkün. Kaç kaydı kurtardığı ölçülmeden yapılmayacak.

**Eşleme nerede duracak:** Koda gömülmeyecek, bir CSV tablosunda (`model_code → family`). Yeni bir model kodu çıktığında kod değil tablo güncellenir; havayolu kendi filosunun tablosunu verebilir.

---

## 4. Karar: veri kalitesi kuralları

| Konu | Ölçüm | Karar |
|---|---|---|
| Tescilsiz kayıt | 1.842 (%0,5) | Uçak seviyesindeki analizden çıkarılır (hangi uçağa ait olduğu bilinmeden eşlemek sahte tekrar üretir). Filo seviyesinde kullanılır |
| Uçak toplam saati | Medyan 45.663; %99,9'luk dilim 140.347; 125-150 bin arası 1.831 kayıt, 150-175 bin arası **8** kayıt; en büyüğü 9.989.946 | **150.000 saat üstü = bilinmiyor** (analizde `null` sayılır, kayıt silinmez). 208 kayıt (%0,06). 150 bin üstünde dağılım aniden kopuyor; üstündekiler yazım hatası (fazladan hane) |
| Biçim geçerliliği ≠ makullük | Okuyucu 9.989.946'yı geçerli sayı olarak kabul etti | Okuyucu biçimi kontrol eder, makullük analiz katmanında kontrol edilir. Ham veri değiştirilmez |

---

## 5. Metin (Görev 5'in girdisi)

50 kayıtlık sabit örneklemden (`ORDER BY md5(source_ref)`, tekrarlanabilir):

- **Kısaltmalar:** konum (FR, STGR, STA/FS/BS, BL, WL, WS), iş (IAW, R&R, C/A, OPS CHECK, BITE), belge (AMM, SRM, MEL, NRC, EA, AD), genel (INOP, PAX, LAV, A/C, P/N). Aynı anlam farklı yazımla: IAW / I.A.W / I/A/W / PER. Tam liste notebook Bulgu 4'te ve sohbet notlarında; `abbreviations.csv`'ye taşınacak.
- **Temizlenecek gürültü:** HTML kalıntıları (`<P>`, `<BR />`, `&NBSP;`, `&AMP;`), bozuk karakter kodlaması (`Â€“`, `Ï¿½`), düz metin `\r\n`, adım işaretleri (`[01]`), birebir tekrar eden adımlar, kalıp önekler (`AIRCRAFT WAS NOT GROUNDED:`), referans numaraları (SRM/AMM bölüm no, iş kartı, PO#, personel no).
- **Referans numaraları neden tehlikeli:** Alakasız iki çatlak raporu aynı standart onarım bölümünü (`SRM 51-40-02`) anabilir; benzerlik modeli bunları "aynı" sanabilir.
- **En zor iş:** Problem ve yapılan iş aynı metinde; ayırıcı operatöre göre değişiyor (` / `, `<[01]`, `C/A-`, `CORRECTIVE ACTION:`, `// SIGNOFF//`). Tekrar tespitinde asıl önemli olan problem kısmı.
- **Yazım hataları:** INTERCOASTAL / INETCOASTAL (doğrusu INTERCOSTAL), STIFFNER.

---

## 6. Açık sorular

1. **`how_discovered` kodlarının anlamı bilinmiyor.** Değerler: V (157.621), O (95.531), 9 (95.153), C (23.190), E (3.307)... FAA'nın yayımlanan belgelerinde (SDRS Field Instructions, Batch File Layout) kod tablosu yok, "açılır listeye bakın" deniyor. İlginç ipucu: `C` kodlu kayıtların **%0'ı** ATA 53, `E` kodlularınki %77. Yani bu alan muayene bulgusu ile işletme arızasını ayırabilir. **Anlamı doğrulanmadan kullanılmayacak** (tahminle karar yok).
2. **1-7 gün çiftlerinin ne kadarı gerçek tekrar?** Görev 6'daki etiketleme ölçecek.
3. **Aynı olay iki kez raporlanabiliyor (Görev 5'te görüldü).** 43 kayıt metninde "previously submitted/reported" geçiyor; örnek: "THIS EVENT WAS PREVIOUSLY SUBMITTED ON AALA202110286979". OperatorControlNumber farklı olduğu için tekillik kuralı bunları yakalamaz ve sahte tekrar üretebilirler. Sayı küçük ama Faz 2'de aynı tescil + çok benzer metin çiftleri kontrol edilecek.
