"""Etiketleme aracı. Çalıştırma: python -m reliability.jobs.label_pairs --n 300

İki kaydı yan yana gösterir, "aynı arıza mı?" diye sorar: y (evet) / n (hayır) / s (atla) / q (çık).
Her cevap anında dosyaya yazılır; q ile çıkıp sonra aynı komutla kaldığın yerden devam edersin.
Etiketleme kuralları: docs/notes/etiketleme.md
"""
import argparse
import csv
import os
import sys
import textwrap
from pathlib import Path

import pandas as pd
import psycopg

from reliability.pairs import load_model_families, sample_pairs

DEFAULT_DSN = "host=127.0.0.1 port=5434 dbname=reliability user=reliability password=reliability_dev"
DATA = Path(__file__).resolve().parents[3] / "data"
LABELS = DATA / "labels.csv"
SKIPPED = DATA / "labels_skipped.csv"
MAX_CHARS = 900  # çok uzun metinlerin yalnızca başı; arıza tanımı hep başta


def load_records(dsn: str) -> pd.DataFrame:
    with psycopg.connect(dsn) as conn:
        cur = conn.execute(
            """select id, aircraft_model, jasc_code, part_name, discrepancy_raw
               from defect_event
               where length(discrepancy_clean) >= 20"""  # boş ve anlamsız kısa metinler etiketlenemez
        )
        df = pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])
    families = load_model_families(DATA / "model_families.csv")
    df["family"] = df["aircraft_model"].map(families)
    # Belirsiz aileler (737*, CL600*) aile karşılaştırmasına girmez (veri raporu, bölüm 3).
    df.loc[df["family"].str.endswith("_UNKNOWN", na=False), "family"] = None
    return df


def read_done(path: Path) -> set[tuple[int, int]]:
    if not path.exists():
        return set()
    with path.open(encoding="utf-8", newline="") as f:
        return {(int(r["left_id"]), int(r["right_id"])) for r in csv.DictReader(f)}


def append_row(path: Path, header: list[str], row: list) -> None:
    new = not path.exists()
    with path.open("a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerow(row)
        f.flush()  # program kapansa bile cevap kaybolmasın


def show(text: str) -> str:
    text = " ".join(text.split())
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS] + " [...]"
    return textwrap.fill(text, width=100, initial_indent="    ", subsequent_indent="    ")


def main() -> None:
    parser = argparse.ArgumentParser(description="Kayıt çiftlerini etiketle")
    parser.add_argument("--n", type=int, default=300, help="hedef etiket sayısı")
    parser.add_argument("--seed", type=int, default=42, help="aynı seed = aynı çiftler")
    args = parser.parse_args()
    sys.stdout.reconfigure(errors="replace")  # metindeki bozuk karakterler Windows konsolunu çökertmesin

    df = load_records(os.environ.get("RELIABILITY_DSN", DEFAULT_DSN))
    # Atlananların yerini doldurmak için hedefin iki katı çift üretilir; sıra seed'e bağlı, hep aynı.
    pairs = sample_pairs(df, n=args.n * 2, seed=args.seed)
    by_id = df.set_index("id")

    labeled, skipped = read_done(LABELS), read_done(SKIPPED)
    print(f"Etiketli: {len(labeled)}/{args.n}, atlanan: {len(skipped)}. Çıkmak için q.\n")

    for p in pairs.itertuples(index=False):
        if len(labeled) >= args.n:
            print(f"Hedefe ulaşıldı: {args.n} etiket.")
            return
        key = (p.left_id, p.right_id)
        if key in labeled or key in skipped:
            continue

        left, right = by_id.loc[p.left_id], by_id.loc[p.right_id]
        print("=" * 104)
        print(f"#{len(labeled) + 1}/{args.n}   {p.family}   JASC {p.jasc_code}")
        print(f"\n  A) parça: {left.part_name}\n{show(left.discrepancy_raw)}")
        print(f"\n  B) parça: {right.part_name}\n{show(right.discrepancy_raw)}\n")

        while (answer := input("Aynı arıza mı? [y/n/s/q] ").strip().lower()) not in {"y", "n", "s", "q"}:
            pass
        if answer == "q":
            print(f"Kaydedildi. Etiketli: {len(labeled)}/{args.n}")
            return
        if answer == "s":
            append_row(SKIPPED, ["left_id", "right_id"], [*key])
            skipped.add(key)
        else:
            append_row(LABELS, ["left_id", "right_id", "same"], [*key, 1 if answer == "y" else 0])
            labeled.add(key)

    print(f"Çiftler bitti. Etiketli: {len(labeled)}/{args.n}. Daha fazlası için --n'i artır.")


if __name__ == "__main__":
    main()
