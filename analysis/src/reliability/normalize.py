"""Teknisyen metnini karşılaştırılabilir hale getirir (Görev 5).

Amaç metni "güzelleştirmek" değil: aynı arızayı anlatan iki kaydın, yazım farkları
yüzünden farklı, alakasız iki kaydın da ortak kalıplar yüzünden benzer görünmesini önlemek.
Kararların gerekçesi: docs/decisions.md.
"""
import csv
import re
from functools import lru_cache
from pathlib import Path

# --- 1. Kaynak sistemlerden kalan gürültü ---------------------------------------------

# HTML etiketleri: <P>, </P>, <BR />. Yalnızca etiket biçimindekiler; "<[01]" bir etiket değil.
_HTML_TAG = re.compile(r"</?[A-Z][A-Z0-9]*\s*/?>")
# HTML varlıkları: &NBSP; &AMP; &#39;
_HTML_ENTITY = re.compile(r"&(?:[A-Z]+|#\d+);")
# Bakım sistemlerinin adım işaretleri: [01] <[02] ;[03]
_STEP_MARKER = re.compile(r"<?\[\d{1,3}\]")
# Bozuk karakter kodlaması (Â€“, Ï¿½) ve diğer ASCII dışı karakterler. Metinler İngilizce.
_NON_ASCII = re.compile(r"[^\x00-\x7F]+")

# --- 2. Doküman referansları ----------------------------------------------------------
# "PER AMM 21-51-00", "I.A.W SRM 51-40-02 AND DWG 114T2170", "IAW CRJ700 SRM 51-42-06-001".
# Neden siliniyor: alakasız iki onarım aynı standart bölümü (ör. SRM 51-40-02) anabilir ve
# benzerlik modeli onları "aynı arıza" sanar. Referans arızayı değil, kullanılan belgeyi anlatır.

_LEAD = r"(?:(?:AS\s+)?PER|I\.?A\.?W\.?|I/A/W|REF\.?|IN\s+ACCORDANCE\s+WITH)"
_DOC = r"(?:AMM|SRM|FIM|TSM|IPC|CMM|SWPM|SOPM|NTM|GMM|MM|DWG|EA|EO|SB|AD|MEL|TASK\s+CARD|TASK)"
# İçinde en az bir rakam olan tanımlayıcı: 21-51-00, 114T2170, B737-700, 001-A01, #5300-03078
_ID = r"[A-Z0-9#./-]*\d[A-Z0-9#./-]*"
# Referansın devamında gelebilen bağlayıcı kelimeler
_JOIN = (
    r"(?:AND|REV|PARA(?:GRAPH)?|STEP|FIG|ITEM|PB|TABLE|PROCEDURE|REPAIR|ALTERNATIVE|NO\.?"
    r"|PART|SECTION|CHAPTER|CH|TASK)"
)

_REFERENCE = re.compile(
    rf"(?:{_LEAD}\s+)?(?:{_ID}\s+){{0,2}}\b{_DOC}\b[\s,:]*(?:(?:{_ID}|{_JOIN})\b[\s,.;:]*)*"
)
# Belgesi silindikten sonra ortada kalan "IAW" ("IAW BOEING", "IAW FEDEX" gibi): tek başına anlamsız.
_DANGLING_LEAD = re.compile(r"(?<![A-Z0-9])(?:I\.?A\.?W\.?|I/A/W)(?![A-Z0-9])")
# İş kartı, sipariş, personel numarası gibi uzun tanımlayıcılar (TTG8Q0028B17, 2637747, V897381).
# Kural: içinde en az 5 rakam olan kelime. İstasyon ve konumlar (FS586, STGR24L, 1540) en fazla
# 4 rakam taşır ve korunur: aynı arızayı bulmada yer bilgisi önemli (FR 65 örneği, veri raporu bölüm 5).
_LONG_ID = re.compile(r"\b(?:[a-z]*\d){5}[a-z0-9]*\b")

# --- 3. Son temizlik ------------------------------------------------------------------
_PUNCTUATION = re.compile(r"[^a-z0-9 ]+")
_WHITESPACE = re.compile(r"\s+")


def load_abbreviations(path: Path) -> dict[str, str]:
    """abbr,expansion sütunlu CSV'yi sözlük olarak okur. Kısaltma büyük harfe, açılım küçük harfe çevrilir."""
    result: dict[str, str] = {}
    with Path(path).open(encoding="utf-8", newline="") as f:
        for row_no, row in enumerate(csv.DictReader(f), start=2):
            abbr = (row["abbr"] or "").strip().upper()
            expansion = (row["expansion"] or "").strip().lower()
            if not abbr:
                continue
            if abbr in result:
                # Aynı kısaltmanın iki farklı açılımı olursa hangisinin kazandığı belirsiz kalır.
                raise ValueError(f"{path}: satır {row_no}: '{abbr}' iki kez tanımlı")
            result[abbr] = expansion
    return result


@lru_cache(maxsize=8)
def _abbreviation_pattern(items: frozenset[tuple[str, str]]) -> re.Pattern[str]:
    # Uzun kısaltma önce denensin: "I/A/W" varken "A/W" yarısını yakalamasın.
    keys = sorted((k for k, _ in items), key=len, reverse=True)
    # Tam kelime: önünde ve arkasında harf/rakam olmamalı. \b kullanılmıyor, çünkü
    # "L/H" ve "A/C" gibi kısaltmalar harf olmayan karakterle bitebiliyor.
    return re.compile(r"(?<![A-Z0-9])(?:" + "|".join(map(re.escape, keys)) + r")(?![A-Z0-9])")


def clean_text(raw: str, abbreviations: dict[str, str]) -> str:
    """Ham metni temizler: gürültüyü ve referansları siler, kısaltmaları açar, küçük harfe çevirir."""
    text = raw.upper()

    text = _HTML_TAG.sub(" ", text)
    text = _HTML_ENTITY.sub(" ", text)
    text = _STEP_MARKER.sub(" ", text)
    text = _NON_ASCII.sub(" ", text)

    text = _REFERENCE.sub(" ", text)
    text = _DANGLING_LEAD.sub(" ", text)

    if abbreviations:
        pattern = _abbreviation_pattern(frozenset(abbreviations.items()))
        text = pattern.sub(lambda m: f" {abbreviations[m.group(0)]} ", text)

    text = text.lower()
    text = _PUNCTUATION.sub(" ", text)
    text = _LONG_ID.sub(" ", text)
    return _WHITESPACE.sub(" ", text).strip()
