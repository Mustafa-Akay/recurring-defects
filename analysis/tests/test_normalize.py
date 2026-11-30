import pytest

from reliability.normalize import clean_text, load_abbreviations

ABBR = {"INOP": "inoperative", "L/H": "left hand", "R/H": "right hand", "ACFT": "aircraft"}


# --- Plandaki testler ---

def test_expands_abbreviation():
    assert clean_text("L/H PACK INOP", ABBR) == "left hand pack inoperative"


def test_whole_word_only():
    assert clean_text("PACK INOPERATIVE", ABBR) == "pack inoperative"


def test_strips_reference_boilerplate():
    assert clean_text("REPLACED VALVE PER AMM 21-51-00.", ABBR) == "replaced valve"


def test_collapses_whitespace_and_newlines():
    assert clean_text("DOOR\n  DAMPER   LOW", ABBR) == "door damper low"


# --- Görev 4'te veride gördüklerimiz ---

def test_keeps_text_after_reference():
    assert clean_text("REPLACED VALVE PER AMM 21-51-00, OPS CHECK GOOD", ABBR) == "replaced valve ops check good"


def test_strips_html_leftovers():
    assert clean_text("LIGHT INOP.(<P>REPLACED LAMP.&NBSP;OPS GOOD.</P>)", ABBR) == "light inoperative replaced lamp ops good"


def test_strips_step_markers():
    assert clean_text("BRACKET CRACKED<[01] REPLACED BRACKET;[02] VERIFIED", ABBR) == "bracket cracked replaced bracket verified"


def test_strips_iaw_reference_variants():
    assert clean_text("INSTALLED CLIP I.A.W SRM 51-40-02 AND DWG 114T2170.", ABBR) == "installed clip"


def test_crlf_and_mojibake():
    assert clean_text("OPS CHECK OF THE\r\nMAIN DOOR STGR24L Â€“ STGR23L", ABBR) == "ops check of the main door stgr24l stgr23l"


def test_drops_dangling_iaw_and_reference_with_colon():
    assert clean_text("ALODINED IAW BOEING SOPM 51-21-10. RELEASED PER MEL: 52-11-01-A", ABBR) == "alodined boeing released"


def test_strips_troubleshooting_manual_reference():
    assert clean_text("SMELL WAS MILD.-PERFORMED TSM 05-50-00-810-813-A, FOUND PACK CONTAMINATED", ABBR) == "smell was mild performed found pack contaminated"


def test_drops_long_identifiers_but_keeps_locations():
    assert clean_text("CORROSION AT FS586 STGR24L, FR 65. SEE CARD TTG8Q0028B17 (2637747)", ABBR) == "corrosion at fs586 stgr24l fr 65 see card"


def test_duplicate_abbreviation_is_an_error(tmp_path):
    csv = tmp_path / "abbr.csv"
    csv.write_text("abbr,expansion\nINOP,inoperative\ninop,not working\n", encoding="utf-8")
    with pytest.raises(ValueError, match="INOP"):
        load_abbreviations(csv)


def test_load_abbreviations(tmp_path):
    csv = tmp_path / "abbr.csv"
    csv.write_text("abbr,expansion\nINOP,inoperative\nL/H,left hand\n", encoding="utf-8")
    assert load_abbreviations(csv) == {"INOP": "inoperative", "L/H": "left hand"}
