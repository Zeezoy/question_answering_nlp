import re

BULAN = [
        "Januari", "Februari", "Maret", "April",
        "Mei", "Juni", "Juli", "Agustus",
        "September", "Oktober", "November", "Desember"
    ]

POLA_BULAN = "|".join(BULAN)
POLA_TANGGAL = rf"\b\d{{1,2}}\s+(?:{POLA_BULAN})\s+\d{{4}}\b"

POLA_TAHUN = r"\b\d{4}\b"

def _ekstrak_date(passage:str):
    
    hasil = re.search(POLA_TANGGAL, passage, re.IGNORECASE)

    if hasil:
        return hasil.group(0)

    hasil = re.search(POLA_TAHUN, passage)

    if hasil:
        return hasil.group(0)

    return None

def _ekstrak_number(passage: str):
    sisa = re.sub(POLA_TANGGAL, " ", passage, flags=re.IGNORECASE)
    sisa = re.sub(POLA_TAHUN, " ", sisa)

    hasil = re.search(r"\b\d+\b", sisa)

    if hasil:
        return hasil.group(0)
    
    return None

STOP_PERTANYAAN = {
    "kota", "mana", "dimana", "apa", "siapa", "kapan", "yang", "dan", "atau",
    "dengan", "untuk", "pada", "dari", "saat", "ketika", "nama", "tempat",
}

PROVINSI_AWAL = (
    "Jawa", "Sumatera", "Sumatra", "Sulawesi", "Kalimantan", "Nusa", "Bali",
    "Maluku", "Papua", "Aceh", "Riau", "Lampung", "Bengkulu", "Jambi",
    "Banten", "Yogyakarta", "Indonesia",
)


def _kata_kunci(pertanyaan: str):
    """Ambil kata penting dari pertanyaan beserta bentuk dasarnya (mis. dilahirkan -> lahir)."""
    hasil = set()
    for kata in re.findall(r"[a-z]+", pertanyaan.lower()):
        if len(kata) < 4 or kata in STOP_PERTANYAAN:
            continue
        hasil.add(kata)
        dasar = re.sub(r"^(?:di|ter|ber)", "", kata)
        dasar = re.sub(r"(?:kan|i)$", "", dasar)
        if len(dasar) >= 4:
            hasil.add(dasar)
    return hasil


def _pilih_tempat(rangkaian: str) -> str:
    """'Jenar, Purworejo, Jawa Tengah' -> 'Purworejo' (buang provinsi, ambil yang paling akhir)."""
    bagian = [b.strip() for b in rangkaian.split(",") if b.strip()]
    bukan_provinsi = [b for b in bagian if not b.startswith(PROVINSI_AWAL)]
    if bukan_provinsi:
        return bukan_provinsi[-1]
    return bagian[0]


def _ekstrak_location(passage: str, pertanyaan: str = ""):
    pola_lokasi = r"\b[Dd]i\s+([A-Z]\w*(?:\s+[A-Z]\w*)*(?:\s*,\s*[A-Z]\w*(?:\s+[A-Z]\w*)*)*)"

    semua = list(re.finditer(pola_lokasi, passage))
    if not semua:
        return None

    terpilih = semua[0]

    kunci = _kata_kunci(pertanyaan)
    if kunci:
        teks_kecil = passage.lower()
        posisi_kunci = [
            m.start()
            for k in kunci
            for m in re.finditer(re.escape(k), teks_kecil)
        ]
        if posisi_kunci:
            # pilih "di" yang paling dekat dengan kata kunci pertanyaan
            terpilih = min(
                semua,
                key=lambda m: min(abs(m.start() - p) for p in posisi_kunci),
            )

    return _pilih_tempat(terpilih.group(1))

POLA_NAMA = r"[A-Z]\w*(?:\s+[A-Z]\w*)*"

PENANDA_PERSON = r"(?:menikah\s+dengan|menikahi|dinikahkan\s+dengan|bersuamikan|beristrikan)"

PENANDA_AYAH = r"(?:putra|putri|anak)\s+(?:dari\s+)?(?:pasangan\s+)?(" + POLA_NAMA + ")"

PENANDA_IBU = (
    r"pasangan\s+" + POLA_NAMA + r"(?:\s+bin\s+" + POLA_NAMA + r")?\s+dan\s+(" + POLA_NAMA + ")"
)

KATA_AWAL_BUKAN_NAMA = {
    "dalam", "pada", "setelah", "selain", "karena", "atau", "kemudian",
    "sebagai", "ketika", "saat", "sejak", "meskipun", "namun", "sekolah",
}


def _awal_kalimat(passage: str, posisi: int) -> bool:
    """True kalau posisi berada di awal kalimat."""
    sebelum = passage[:posisi].rstrip()
    return sebelum == "" or sebelum[-1] in ".!?"


def _ekstrak_person(passage: str, pertanyaan: str, nama: str = ""):
    kata_ganti = {"Ia", "Dia", "Beliau"}
    pertanyaan_kecil = pertanyaan.lower()

    # Pertanyaan tentang orang tua: pakai penanda "putra dari" / "anak dari pasangan".
    # Gelar (mis. "Sultan") yang juga ada di pertanyaan tetap boleh, selama
    # seluruh nama kandidat bukan bagian dari pertanyaan.
    if re.search(r"\b(?:ayah|ayahanda|bapak)\b", pertanyaan_kecil):
        for m in re.finditer(PENANDA_AYAH, passage):
            if m.group(1).lower() not in pertanyaan_kecil:
                return m.group(1)
        return None

    if re.search(r"\b(?:ibu|ibunda)\b", pertanyaan_kecil):
        for m in re.finditer(PENANDA_IBU, passage):
            if m.group(1).lower() not in pertanyaan_kecil:
                return m.group(1)
        return None

    # 1) Kata penanda eksplisit, mis. "menikah dengan Raden Adipati Joyodiningrat"
    for m in re.finditer(PENANDA_PERSON + r"\s+(" + POLA_NAMA + ")", passage):
        k = m.group(1)
        if not any(kata.lower() in pertanyaan_kecil for kata in k.split()):
            return k

    # Pertanyaan tentang pasangan harus dijawab lewat kata penanda;
    # kalau tidak ada, kembalikan None supaya pipeline mencoba passage berikutnya.
    if re.search(r"\b(?:suami|istri|isteri)\b", pertanyaan_kecil):
        return None

    # 2) Kandidat huruf kapital, dengan penyaringan
    for m in re.finditer(POLA_NAMA, passage):
        k = m.group(0)
        if k in kata_ganti:
            continue
        if k in BULAN:
            continue
        if k.lower() in KATA_AWAL_BUKAN_NAMA:
            continue
        # satu kata di awal kalimat biasanya hanya kapital biasa (mis. "Ayahnya")
        if " " not in k and _awal_kalimat(passage, m.start()):
            continue
        if any(kata.lower() in pertanyaan_kecil for kata in k.split()):
            continue

        return k

    if nama and re.search(r"\b(?:Ia|ia|Dia|dia|Beliau|beliau)\b", passage):
        return nama

    return None

def _ekstrak_description(passage: str):
    hasil = passage.strip()

    if hasil:
        return hasil

    return None

def extract_answer(
    passage: str,
    answer_type: str,
    pertanyaan: str = "",
    nama: str = ""
):
    if answer_type == "DATE":
        return _ekstrak_date(passage)

    elif answer_type == "NUMBER":
        return _ekstrak_number(passage)

    elif answer_type == "LOCATION":
        return _ekstrak_location(passage, pertanyaan)

    elif answer_type == "PERSON":
        return _ekstrak_person(passage, pertanyaan, nama)

    elif answer_type == "DESCRIPTION":
        return _ekstrak_description(passage)

    return None