"""discrepancy_raw → discrepancy_clean. Çalıştırma: python -m reliability.jobs.clean_discrepancies

Her çalıştırmada TÜM kayıtları yeniden temizler. Temizleme kuralları ya da kısaltma sözlüğü
değiştiğinde eski sonuçlar kalmasın diye; 376 bin kayıt bir dakikanın altında sürüyor.
"""
import os
import time
from pathlib import Path

import psycopg

from reliability.normalize import clean_text, load_abbreviations

DEFAULT_DSN = "host=127.0.0.1 port=5434 dbname=reliability user=reliability password=reliability_dev"
ABBREVIATIONS = Path(__file__).resolve().parents[3] / "data" / "abbreviations.csv"


def main() -> None:
    dsn = os.environ.get("RELIABILITY_DSN", DEFAULT_DSN)
    abbreviations = load_abbreviations(ABBREVIATIONS)
    started = time.perf_counter()

    # İki bağlantı: biri okurken (sunucu tarafı imleç), diğeri yazar.
    with psycopg.connect(dsn) as reader, psycopg.connect(dsn) as writer:
        # Sonuçlar önce geçici tabloya COPY ile gider, sonra tek bir UPDATE ile ana tabloya.
        # 376 bin ayrı UPDATE yerine tek komut: hem hızlı hem tek transaction (yarım kalmaz).
        writer.execute("create temp table cleaned (id bigint primary key, txt text not null) on commit drop")

        count = 0
        # İsimli imleç = sunucu tarafı: 376 bin metnin hepsi birden belleğe alınmaz, parça parça gelir.
        with reader.cursor(name="raw_texts") as src, writer.cursor().copy(
            "copy cleaned (id, txt) from stdin"
        ) as copy:
            src.itersize = 5000
            src.execute("select id, discrepancy_raw from defect_event")
            for event_id, raw in src:
                copy.write_row((event_id, clean_text(raw, abbreviations)))
                count += 1

        updated = writer.execute(
            "update defect_event d set discrepancy_clean = c.txt from cleaned c where d.id = c.id"
        ).rowcount
        writer.commit()

    print(f"Okunan: {count}, güncellenen: {updated}, sözlük: {len(abbreviations)} kısaltma, "
          f"süre: {time.perf_counter() - started:.1f} sn")


if __name__ == "__main__":
    main()
