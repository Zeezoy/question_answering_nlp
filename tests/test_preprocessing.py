from src.preprocessing import (
    STOPWORDS,
    case_folding,
    clean_text,
    preprocess,
    remove_stopwords,
    tokenize,
    stem,
)


def test_stopwords_minimal():
    assert {"kapan", "di", "yang"} <= set(STOPWORDS)


def test_case_folding():
    assert case_folding("Soekarno LAHIR") == "soekarno lahir"


def test_clean_text_buang_tanda_baca():
    assert clean_text("Dr. Hatta, lahir 1902!").lower().split() == ["dr", "hatta", "lahir", "1902"]


def test_clean_text_ganti_spasi_bukan_hapus():
    assert clean_text("pro-klamasi 3.5").split() == ["pro", "klamasi", "3", "5"]


def test_tokenize():
    assert tokenize("a  b\tc") == ["a", "b", "c"]


def test_tokenize_kosong():
    assert tokenize("") == []


def test_remove_stopwords():
    assert remove_stopwords(["kapan", "soekarno", "lahir"], {"kapan"}) == ["soekarno", "lahir"]


def test_preprocess_pertanyaan():
    assert preprocess("Kapan Soekarno lahir?") == ["soekarno", "lahir"]


def test_preprocess_kalimat_dengan_tanggal():
    assert preprocess("Soekarno lahir di Surabaya, 6 Juni 1901.") == [
        "soekarno", "lahir", "surabaya", "6", "juni", "1901",
    ]


def test_preprocess_kosong_dan_tanda_baca_saja():
    assert preprocess("") == []
    assert preprocess("???") == []

def test_preprocess_memakai_stemming():
    hasil = preprocess("Ia memproklamasikan kemerdekaan")
    assert "memproklamasikan" not in hasil
    assert "proklamasi" in hasil
    assert "merdeka" in hasil

def test_stem_sama_dengan_bentuk_tanpa_awalan():
    assert stem("memproklamasikan") == stem("diproklamasikan")

def test_bentuk_sama():
    assert stem("dilahirkan") == stem("lahir")
    assert stem("melahirkan") == stem("lahir")

def test_nama_tokoh_tidak_berubah():
    for n in ["soekarno", "hatta", "sudirman", "dewantara", "kartini", "sjahrir",
              "dhien", "pattimura", "diponegoro", "yani", "hasanuddin"]:
        assert stem(n) == n

def test_angka_dan_kata_pendek():
    assert stem("1901") == "1901"
    assert len(stem("dibuat")) >= 4

def test_preprocess_lama_tetap():
    assert preprocess("Kapan Soekarno lahir?") == ["soekarno", "lahir"]