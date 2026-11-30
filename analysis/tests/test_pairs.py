import pandas as pd
import pytest

from reliability.pairs import load_model_families, sample_pairs


@pytest.fixture
def df():
    """Yapay veri: 6 aile (kayıt sayısı farklı), her ailede 2 JASC, birkaç parça adı.
    En küçük aile (F6) "en büyük 5" dışında kalmalı; 'NONE' parça adı bilinmiyor sayılmalı."""
    rows = []
    next_id = 1
    sizes = {"F1": 60, "F2": 50, "F3": 40, "F4": 30, "F5": 20, "F6": 10}
    for family, size in sizes.items():
        for i in range(size):
            rows.append({
                "id": next_id,
                "family": family,
                "jasc_code": "5320" if i % 2 else "3350",
                "part_name": ["SKIN", "FRAME", "BATTERY PACK", "NONE"][i % 4],
            })
            next_id += 1
    rows.append({"id": next_id, "family": None, "jasc_code": "5320", "part_name": "SKIN"})  # ailesi bilinmeyen
    return pd.DataFrame(rows)


def _with_details(p, df):
    return (p[["left_id", "right_id", "same_part"]].merge(df, left_on="left_id", right_on="id")
             .merge(df, left_on="right_id", right_on="id", suffixes=("_l", "_r")))


# --- Plandaki testler (model yerine aile) ---

def test_pairs_share_family_and_jasc(df):
    m = _with_details(sample_pairs(df, n=50, seed=1), df)
    assert (m.jasc_code_l == m.jasc_code_r).all()
    assert (m.family_l == m.family_r).all()


def test_no_self_pairs(df):
    p = sample_pairs(df, 50, 1)
    assert (p.left_id != p.right_id).all()


def test_same_seed_same_pairs(df):
    assert sample_pairs(df, 50, 1).equals(sample_pairs(df, 50, 1))


def test_draws_from_top_five_families(df):
    assert set(sample_pairs(df, 50, 1).family) <= {"F1", "F2", "F3", "F4", "F5"}


# --- Eklenenler ---

def test_different_seed_different_pairs(df):
    assert not sample_pairs(df, 50, 1).equals(sample_pairs(df, 50, 2))


def test_half_same_part_half_different_part(df):
    p = sample_pairs(df, 50, 1)
    m = _with_details(p, df)
    assert p.same_part.sum() == 25
    assert ((m.part_name_l == m.part_name_r) == m.same_part).all()


def test_unknown_part_names_are_not_used(df):
    m = _with_details(sample_pairs(df, 50, 1), df)
    assert not m.part_name_l.eq("NONE").any() and not m.part_name_r.eq("NONE").any()


def test_no_duplicate_pairs(df):
    p = sample_pairs(df, 50, 1)
    keys = {tuple(sorted(k)) for k in zip(p.left_id, p.right_id)}
    assert len(keys) == len(p)


def test_input_order_does_not_matter(df):
    shuffled = df.sample(frac=1, random_state=7)
    assert sample_pairs(df, 50, 1).equals(sample_pairs(shuffled, 50, 1))


def test_load_model_families(tmp_path):
    csv = tmp_path / "families.csv"
    csv.write_text("model_code,family\n7378H4,B737NG\n737*,B737_UNKNOWN\n", encoding="utf-8")
    assert load_model_families(csv) == {"7378H4": "B737NG", "737*": "B737_UNKNOWN"}
