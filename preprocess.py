# Pipeline preprocessing resep masakan Nusantara (dipakai identik untuk indexing dan query)
import re, html, unicodedata
from functools import lru_cache
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

_stemmer = StemmerFactory().create_stemmer()

STOPWORDS_BAWAAN = set(StopWordRemoverFactory().get_stop_words())

# Stopword tambahan khusus domain resep (kata prosedural/takaran yang tidak membedakan resep)
# "buah" sengaja tidak dimasukkan: takaran "3 buah" sudah dibuang regex, dan "es buah" adalah nama masakan
STOPWORDS_DOMAIN = {
    "resep", "bahan", "cara", "membuat", "buat", "langkah", "porsi", "persiapan", "sajian",
    "sajikan", "hidangkan", "siap", "selesai", "masukkan", "tambahkan", "aduk", "campur",
    "campurkan", "angkat", "tiriskan", "diamkan", "ratakan", "kemudian", "lalu", "setelah",
    "selanjutnya", "hingga", "sampai", "agar", "supaya", "bisa", "dapat", "jika", "apabila",
    "secukupnya", "sedikit", "sdm", "sdt", "sendok", "gram", "siung", "lembar", "butir",
    "ruas", "batang", "ikat", "bungkus", "potong", "iris", "gelas", "mangkok", "menit", "jam",
    "detik", "api", "kecil", "sedang", "besar", "bagian", "lagi", "juga", "pun", "yaitu",
    "seperti", "sesuai", "selera", "rasa", "enak", "mudah", "praktis", "nikmat", "lezat",
}

# kata yang salah di-stem Sastrawi (asinan menjadi asin), dipertahankan apa adanya
_KECUALI_STEM = {"asinan"}

_SATUAN = (r"(?:sdm|sdt|sendok(?:\s+(?:makan|teh))?|gram|gr|g|kg|kilo|ons|ml|liter|l|cc|cm|mm|"
           r"buah|biji|butir|siung|lembar|batang|btg|ruas(?:\s+jari)?|ikat|potong|iris|bungkus|sachet|sct|"
           r"pcs|cup|gelas|mangkok|piring|genggam|sejumput|porsi|menit|jam|detik|derajat|celcius)")
_RE_TAKARAN = re.compile(r"\b\d+(?:[.,/\u2044]\d+)?(?:\s*[-\u2013]\s*\d+(?:[.,/\u2044]\d+)?)?\s*" + _SATUAN + r"\b")
_RE_TAG   = re.compile(r"<[^>]+>")
_RE_URL   = re.compile(r"https?://\S+|www\.\S+")
_RE_EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF\u2B00-\u2BFF\uFE0F\u200d]")

MIN_PANJANG = 2   # panjang minimal token, 2 supaya "es" dan "mi" (es cendol, mi goreng) tidak hilang


@lru_cache(maxsize=None)
def _stem(w):
    return w if w in _KECUALI_STEM else _stemmer.stem(w)

STOPWORDS = STOPWORDS_BAWAAN | STOPWORDS_DOMAIN
_STOP_STEMMED = {_stem(w) for w in STOPWORDS_DOMAIN} | STOPWORDS_BAWAAN


# cleaning + case folding: HTML, URL, emoji, takaran, angka, tanda baca
def clean_text(text):
    text = html.unescape(text or "")
    text = _RE_TAG.sub(" ", text)
    text = unicodedata.normalize("NFKC", text)
    text = _RE_URL.sub(" ", text)
    text = _RE_EMOJI.sub(" ", text)
    text = text.lower()
    text = _RE_TAKARAN.sub(" ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def tokenize(text):
    return [t for t in text.split() if len(t) >= MIN_PANJANG]


# teks mentah -> list token (cleaning, tokenisasi, stopword, stemming)
def preprocess(text):
    tokens = [t for t in tokenize(clean_text(text)) if t not in STOPWORDS]
    stems = [_stem(t) for t in tokens]
    return [s for s in stems if len(s) >= MIN_PANJANG and s not in _STOP_STEMMED]
