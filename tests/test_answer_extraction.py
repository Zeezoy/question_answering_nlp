from src.answer_extraction import extract_answer


def test_date_lengkap():
    assert extract_answer("Soekarno lahir di Surabaya pada 6 Juni 1901.", "DATE") == "6 Juni 1901"


def test_date_proklamasi():
    assert extract_answer("Proklamasi dibacakan pada 17 Agustus 1945 di Jakarta.", "DATE") == "17 Agustus 1945"


def test_date_tahun_saja():
    assert extract_answer("Ia wafat pada tahun 1970.", "DATE") == "1970"


def test_number():
    assert extract_answer("Tokoh ini memiliki 3 anak.", "NUMBER") == "3"


def test_location_sudirman():
    assert extract_answer(
        "Jenderal Sudirman lahir di Purbalingga pada 24 Januari 1916.", "LOCATION"
    ) == "Purbalingga"


def test_location_hatta():
    assert extract_answer(
        "Mohammad Hatta lahir di Bukittinggi pada 12 Agustus 1902.", "LOCATION"
    ) == "Bukittinggi"


def test_person_singkirkan_nama_di_pertanyaan():
    """Tantangan: nama yang sudah ada di pertanyaan bukan jawaban."""
    hasil = extract_answer(
        "Ia memproklamasikan kemerdekaan Indonesia bersama Mohammad Hatta pada 17 Agustus 1945.",
        "PERSON",
        "Siapa yang mendampingi Soekarno memproklamasikan kemerdekaan Indonesia?",
    )
    assert hasil == "Mohammad Hatta"


def test_description():
    hasil = extract_answer(
        "Ia dijuluki Bapak Koperasi Indonesia karena perannya dalam gerakan koperasi.",
        "DESCRIPTION",
    )
    assert hasil is not None and "Bapak Koperasi" in hasil


def test_tidak_ditemukan():
    assert extract_answer("Ia seorang pahlawan.", "DATE") is None


def test_location_pilih_di_dekat_kata_kunci_lahir():
    """Regresi: 'Jenar, Purworejo' -> jawaban Purworejo, bukan Jenar."""
    hasil = extract_answer(
        "Ahmad Yani merupakan salah satu tokoh militer Indonesia yang lahir di Jenar, "
        "Purworejo, Jawa Tengah pada tanggal 19 Juni 1922.",
        "LOCATION",
        "Di kota mana Ahmad Yani lahir?",
    )
    assert hasil == "Purworejo"


def test_location_di_terdekat_kata_kunci():
    hasil = extract_answer(
        "Ia bersekolah di Magelang lalu lahir di Bandung pada 1900.",
        "LOCATION",
        "Di mana ia lahir?",
    )
    assert hasil == "Bandung"


def test_person_suami_kartini():
    """Regresi: kata awal kalimat 'Ayahnya' bukan nama; pakai penanda 'menikah dengan'."""
    hasil = extract_answer(
        "Ayahnya kemudian memutuskan Kartini menikah dengan Raden Adipati Joyodiningrat, Bupati Rembang.",
        "PERSON",
        "Siapa nama suami R.A. Kartini?",
    )
    assert hasil == "Raden Adipati Joyodiningrat"


def test_person_abaikan_kata_awal_kalimat_bukan_nama():
    assert extract_answer(
        "Ayahnya merupakan Bupati Jepara.",
        "PERSON",
        "Siapa nama suami R.A. Kartini?",
    ) != "Ayahnya"


def test_person_pasangan_tanpa_penanda_kembalikan_none():
    """Passage tanpa 'menikah dengan' tidak boleh menghasilkan jawaban untuk soal suami."""
    assert extract_answer(
        "Ayahnya merupakan Bupati Jepara.",
        "PERSON",
        "Siapa nama suami R.A. Kartini?",
    ) is None