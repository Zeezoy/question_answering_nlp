# Question Answering Informasi Tokoh (Tanpa LLM) - TP PBA 2026

Sistem tanya jawab sederhana tentang 11 tokoh pahlawan Indonesia. Alurnya:
preprocessing (termasuk stemming), klasifikasi pertanyaan berbasis aturan,
retrieval passage dengan TF-IDF dan cosine similarity, lalu ekstraksi jawaban.

## Setup (Windows PowerShell)

```
git clone https://github.com/Zeezoy/question_answering_nlp.git
cd question_answering_nlp
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Kalau `Activate.ps1` ditolak, jalankan sekali:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
Di Git Bash, aktifkan venv dengan `source venv/Scripts/activate`.

## Menjalankan

| Perintah | Fungsi |
|---|---|
| `python main.py` | Mode tanya jawab interaktif |
| `python main.py --evaluasi` | Evaluasi terhadap seluruh soal uji |
| `python -m pytest -q` | Menjalankan tes |

## Struktur folder

```
question_answering_nlp/
├── data/corpus/       # biografi tokoh (tokoh_01.json - tokoh_11.json)
├── data/questions/    # questions.csv (soal uji dan ground truth)
├── src/               # modul sistem
├── tests/             # tes dan data contoh
├── main.py            # antarmuka baris perintah
├── conftest.py
├── requirements.txt
└── README.md
```

## Format data

Satu berkas per tokoh di `data/corpus/`, berisi `id`, `nama`, `kategori`,
`teks_biografi`, `sumber`, dan `tanggal_akses`.

Kolom `data/questions/questions.csv`:
`no,pertanyaan,tipe_pertanyaan,ground_truth,tipe_jawaban,id_tokoh`

## Hasil evaluasi

Baseline adalah kode pada tag `v1-baseline`. Hasil terbaru adalah kode setelah
penambahan stemming dan perbaikan retrieval.

| Soal | Baseline | Terbaru |
|---|---|---|
| Nomor 1-36 | 30/36 (83,3%) | 33/36 (91,7%) |
| Nomor 37-46 | 7/10 (70,0%) | 8/10 (80,0%) |
| Total | 37/46 (80,4%) | 41/46 (89,1%) |

Soal yang masih salah pada hasil terbaru: nomor 19, 20, 33, 44, dan 45.

Catatan: jawaban dinilai benar dengan pencocokan substring, sehingga jawaban
berupa kalimat utuh yang memuat ground truth juga dihitung benar.

## Pembagian anggota

| Anggota | Nama | Bagian | Berkas utama |
|---|---|---|---|
| 1 | Fevoura Agnesia Tatontos (245150207111058) | Arsitektur, preprocessing, retrieval | `src/preprocessing.py`, `src/retrieval.py`, `src/qa_pipeline.py` |
| 2 | Nafisa Rafa Zarin (245150200111050) | Klasifikasi dan ekstraksi jawaban | `src/question_classifier.py`, `src/answer_type.py`, `src/answer_extraction.py` |
| 3 | Aisyah Nina Nandasari (245150201111028) | Korpus, soal uji, evaluasi | `data/`, `src/evaluation.py`, `main.py`, `README.md` |
