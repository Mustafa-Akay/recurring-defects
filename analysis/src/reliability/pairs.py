"""Etiketleme için kayıt çifti seçimi (Görev 6).

Etiketli set, Faz 2'de benzerlik modelinin doğruluğunu ölçecek cetvel. Bu yüzden:
- Çiftler aynı aile + aynı JASC içinden: model de aynı yerden aday üretecek; ölçüm gerçek işi yansıtsın.
- Yarısı aynı parça adlı, yarısı farklı: rastgele çiftlerin neredeyse hepsi "farklı" çıkardı ve
  set "hep hayır de" diyen bir modeli bile başarılı gösterirdi (dengesiz set tuzağı).
- Aynı seed → aynı çiftler: etiketleme günlere bölünebilir, başkası aynı seti yeniden üretebilir.
"""
import csv
from pathlib import Path

import numpy as np
import pandas as pd

TOP_FAMILIES = 5
# SDR'de parça adı bilinmediğinde boş bırakılmıyor, bu değerler yazılıyor (Görev 6'da ölçüldü:
# NONE 25.898, UNKNOWN 23.798 kayıt). Bunlar "aynı parça" sayılırsa denge bozulur.
MISSING_PARTS = {"NONE", "UNKNOWN", "UNK", "N/A", "NA", "UNKNOWN PART"}


def load_model_families(path: Path) -> dict[str, str]:
    """model_code,family sütunlu CSV'yi sözlük olarak okur."""
    with Path(path).open(encoding="utf-8", newline="") as f:
        return {row["model_code"].strip(): row["family"].strip() for row in csv.DictReader(f)}


def sample_pairs(df: pd.DataFrame, n: int, seed: int) -> pd.DataFrame:
    """En büyük 5 aileden, aynı aile + aynı JASC içinde n çift seçer; yarısı aynı parça adlı.

    df sütunları: id, family, jasc_code, part_name.
    Dönüş sütunları: left_id, right_id, family, jasc_code, same_part.
    """
    rng = np.random.default_rng(seed)

    d = df[df["family"].notna()].copy()
    d["part"] = d["part_name"].fillna("").str.strip().str.upper()
    d = d[(d["part"] != "") & ~d["part"].isin(MISSING_PARTS)]
    # Girdi sırası sonucu etkilemesin: her şey id'ye göre sıralı başlar.
    d = d.sort_values("id", kind="stable").reset_index(drop=True)

    counts = d["family"].value_counts()
    # Eşit sayıda kayıt varsa ada göre: sonuç belirsiz kalmasın.
    top = sorted(counts.index, key=lambda f: (-counts[f], f))[:TOP_FAMILIES]
    d = d[d["family"].isin(top)].reset_index(drop=True)

    n_same = n // 2
    pairs = _draw(d, rng, n_same, same_part=True) + _draw(d, rng, n - n_same, same_part=False)
    order = rng.permutation(len(pairs))  # etiketleyen önce hep "aynı"ları görmesin

    out = pd.DataFrame([pairs[i] for i in order],
                       columns=["left_id", "right_id", "family", "jasc_code", "same_part"])
    return out.reset_index(drop=True)


def _draw(d: pd.DataFrame, rng: np.random.Generator, k: int, *, same_part: bool) -> list[tuple]:
    """Önce rastgele bir kayıt (çapa), sonra aynı grupta koşula uyan rastgele bir eş seçer.
    Çapa kayıtlar arasından eşit olasılıkla seçildiği için büyük gruplar daha sık gelir:
    set, verideki dağılımı yansıtır."""
    if k == 0:
        return []
    group_cols = ["family", "jasc_code"] + (["part"] if same_part else [])
    groups = {key: g for key, g in d.groupby(group_cols, sort=True)}

    if same_part:
        eligible = [key for key, g in groups.items() if len(g) >= 2]
    else:
        eligible = [key for key, g in groups.items() if g["part"].nunique() >= 2]
    if not eligible:
        raise ValueError("Koşula uyan çift yok")
    anchors = pd.concat([groups[key] for key in eligible]).sort_values("id", kind="stable")

    ids = anchors["id"].to_numpy()
    keys = [tuple(r) for r in anchors[group_cols].itertuples(index=False)]
    seen: set[tuple[int, int]] = set()
    result: list[tuple] = []

    for _ in range(k * 50):
        i = int(rng.integers(len(ids)))
        g = groups[keys[i]]
        anchor_part = g.loc[g["id"] == ids[i], "part"].iloc[0]
        candidates = g[(g["id"] != ids[i]) & ((g["part"] == anchor_part) == same_part)]
        if candidates.empty:
            continue
        partner = int(candidates["id"].iloc[int(rng.integers(len(candidates)))])
        pair = (int(min(ids[i], partner)), int(max(ids[i], partner)))
        if pair in seen:
            continue
        seen.add(pair)
        result.append((*pair, keys[i][0], keys[i][1], same_part))
        if len(result) == k:
            return result
    raise ValueError(f"{k} çift istendi, yalnızca {len(result)} bulundu")
