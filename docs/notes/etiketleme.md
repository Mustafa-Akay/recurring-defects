# Etiketleme kuralları ve kararsız örnekler (Görev 6)

Araç: `python -m reliability.jobs.label_pairs --n 300` (`analysis` klasöründen, venv açıkken).
Sonuç: `analysis/data/labels.csv` (`left_id,right_id,same`). Atlananlar: `labels_skipped.csv`.

## Soru: "Bu iki kayıt aynı arızayı mı anlatıyor?"

Güvenilirlik mühendisinin gözüyle: **iki kaydı aynı arıza kümesine koyar mıydım?**

**Evet (y)**: aynı bileşen (ya da aynı tip bileşen) **ve** aynı arıza/hasar türü.
- "R1 door assist bottle low pressure" ↔ "L1 door assist bottle requires servicing": evet (kapı farklı, arıza aynı).
- "Floor beam corrosion at BS 947" ↔ "Floor beam corrosion at BS 500": evet (konum farklı, bileşen tipi ve hasar aynı).

**Hayır (n)**: bileşen farklı **ya da** arıza türü farklı.
- "Floor beam corrosion" ↔ "Floor beam crack": hayır (hasar türü farklı; korozyon ile yorulma çatlağının nedeni ve çözümü farklı).
- "Emergency light battery failed" ↔ "Emergency light lens broken": hayır (aynı sistem, farklı arıza).

**Atla (s)**: metin anlaşılmıyor ya da karar vermek için bilgi yok. Az kullan; her atlama etiketin değil bilginin eksikliğidir.

**Dikkat edilmeyecekler:** uçak (tescil ve tarih bilerek gösterilmiyor, "aynı uçak" bilgisi kararı etkilemesin), yazım farkı (TOILET = LAVATORY), referans numaraları, yapılan işin ayrıntısı (biri "replaced", diğeri "repaired" olabilir).

**Parça adı bir ipucu, karar değil.** Set dengeli olsun diye çiftlerin yarısı aynı `part_name`'li seçildi. Ama parça adı serbest yazılıyor: aracın ilk çifti "HINGE FITTING" ↔ "HINGE ARM" (farklı ad), ikisi de "elevator hinge arm fitting'de aşırı boşluk": **aynı arıza**. Metne bak.

## Kararsız kaldığım örnekler

Bunlar "tekrar" tanımının sınırları. Her biri için: çift no, kısa özet, verdiğim karar, neden.

| # | A | B | Karar | Neden |
|---|---|---|---|---|
| | | | | |
