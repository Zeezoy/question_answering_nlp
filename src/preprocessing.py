import re
STOPWORDS: set = {"kapan", "siapa", "dimana", "di", "berapa",
    "apa", "apakah", "bagaimana", "mengapa",
    "kenapa", "mana",

    "dan", "atau", "yang", "dengan", "untuk",
    "dari", "pada", "dalam", "kepada", "terhadap",
    "oleh", "sebagai", "serta", "karena", "tetapi",

    "adalah", "merupakan", "yaitu", "ini", "itu",
    "juga", "telah", "sudah", "akan", "pernah",
    "dapat", "menjadi", "seorang", "tersebut", "saat"}

PROTECTED: set = { "soekarno", "mohammad", "hatta", "jenderal", "sudirman",
    "ki", "hajar", "dewantara", "kartini", "sutan", "sjahrir",
    "cut", "nyak", "dhien", "pattimura", "pangeran", "diponegoro",
    "ahmad", "yani", "sultan", "hasanuddin" }

PREFIXES: list = [ "meng", "meny", "peng", "peny", "mem", "men",
                  "pem", "pen", "ber", "ter", "per", "me", "di", "pe", "ke", "se" ]

SUFFIXES: list = ["kan", "nya", "lah", "kah", "an", "i" ]

MIN_STEM = 4

def stem(kata: str) -> str: 
    if kata in PROTECTED or any(char.isdigit() for char in kata):
        return kata 
    
    hasil = kata


    for prefix in PREFIXES:
        if hasil.startswith(prefix):
            calon = hasil[len(prefix):]

            if len(calon) >= MIN_STEM:
                hasil = calon 
                break

    for suffix in SUFFIXES:
        if hasil.endswith(suffix):
            calon = hasil[:-len(suffix)]

            if len(calon) >= MIN_STEM:
                hasil = calon
                break

    return hasil
def case_folding(teks: str) -> str:
    return teks.lower()


def clean_text(teks: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]", " ", teks)


def tokenize(teks: str) -> list:
    return teks.split()


def remove_stopwords(tokens: list, stopwords: set = None) -> list:
    if stopwords is None:
        stopwords = STOPWORDS

    return [t for t in tokens if t not in stopwords]


def preprocess(teks: str) -> list:
    teks = case_folding(teks)
    teks = clean_text(teks)
    tokens = tokenize(teks)
    tokens = remove_stopwords(tokens)
    return [stem(t) for t in tokens]