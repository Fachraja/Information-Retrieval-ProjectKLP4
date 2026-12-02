# Mesin pencari Lucene untuk antarmuka Streamlit (disalin dari notebook UAS, bagian 9 sampai 13)
import json
import os
from collections import Counter

import math
try:
    import lucene
except ImportError as e:
    raise ImportError("PyLucene belum terpasang di kernel ini. Jalankan Jupyter dari venv WSL atau Docker yang berisi PyLucene (lihat catatan di atas).") from e

# JVM harus hidup sebelum import kelas org.apache.*
if not lucene.getVMEnv():
    lucene.initVM(vmargs=["-Djava.awt.headless=true"])

from java.nio.file import Paths
from org.apache.lucene.analysis.core import WhitespaceAnalyzer
from org.apache.lucene.analysis.standard import StandardAnalyzer
from org.apache.lucene.document import Document, Field, FieldType, StoredField, StringField, TextField
from org.apache.lucene.index import DirectoryReader, IndexWriter, IndexWriterConfig, MultiTerms, Term
from org.apache.lucene.queryparser.classic import QueryParser
from org.apache.lucene.search import BooleanClause, BooleanQuery, BoostQuery, DocIdSetIterator, IndexSearcher, TermQuery
from org.apache.lucene.search.similarities import BM25Similarity, ClassicSimilarity, LMDirichletSimilarity
from org.apache.lucene.store import FSDirectory
from org.apache.lucene.util import BytesRef, BytesRefIterator

from preprocess import clean_text, preprocess as pre   # pipeline yang sama untuk indexing dan query

print("Lucene versi:", lucene.VERSION)

FIELD = "konten"
INDEX_DIR = "index"
MU = 250.0   # parameter LM Dirichlet, dipilih untuk dokumen pendek (rata-rata ~130 token); bawaan Lucene 2000

# dua model utama (kelas similarity berbeda) dan satu cadangan
MODEL = {
    "bm25": lambda: BM25Similarity(1.2, 0.75),   # k1=1.2, b=0.75
    "lmdir": lambda: LMDirichletSimilarity(MU),
    "tfidf": lambda: ClassicSimilarity(),
}


# satu tuple = satu kelompok kata/frasa yang saling bersinonim (berlaku dua arah)
KELOMPOK = [
    ("cabai", "cabe", "lombok"),
    ("bawang merah", "brambang"),
    ("bawang bombay", "bawang bombai"),
    ("singkong", "ubi kayu", "ketela pohon"),
    ("gula merah", "gula jawa", "gula aren"),
    ("terasi", "belacan", "trasi"),
    ("kol", "kubis"),
    ("tumis", "oseng"),
    ("bakar", "panggang"),
    ("rebus", "godok"),
    ("sup", "sop"),
    ("kari", "kare"),
    ("sambal", "sambel"),
    ("serai", "sereh"),
    ("laos", "lengkuas"),
    ("kunyit", "kunir"),
    ("tauge", "kecambah"),
    ("daun jeruk", "jeruk purut"),
    ("bakso", "baso"),
    ("kerupuk", "krupuk"),
]


def ekspansi(query):
    # kembalikan frasa sinonim yang BELUM ada di query (masih berupa teks mentah)
    teks = f" {clean_text(query)} "
    tambah = []
    for grup in KELOMPOK:
        if any(f" {f} " in teks for f in grup):
            tambah += [f for f in grup if f" {f} " not in teks]
    return tambah


def bobot_query(query, sinonim=False, bobot_sinonim=0.5):
    # query mentah -> {term: bobot}, lewat preprocess.py yang sama dengan indexing
    w = {t: float(c) for t, c in Counter(pre(query)).items()}
    if sinonim:
        for frasa in ekspansi(query):
            for t in pre(frasa):
                w.setdefault(t, bobot_sinonim)
    return w


def _query(bobot):
    b = BooleanQuery.Builder()
    for t, w in bobot.items():
        q = TermQuery(Term(FIELD, t))
        b.add(BoostQuery(q, float(w)) if w != 1.0 else q, BooleanClause.Occur.SHOULD)
    return b.build()


def _l2(v):
    n = math.sqrt(sum(x * x for x in v.values())) or 1.0
    return {t: x / n for t, x in v.items()}


class Mesin:
    def __init__(self, root=INDEX_DIR):
        self.root = root
        self._reader = {}
        self._searcher = {}
        self._std = StandardAnalyzer()

    def attach(self):
        # panggil di awal thread baru sebelum memakai Lucene
        lucene.getVMEnv().attachCurrentThread()

    def reader(self, indeks):
        if indeks not in self._reader:
            self._reader[indeks] = DirectoryReader.open(FSDirectory.open(Paths.get(os.path.join(self.root, indeks))))
        return self._reader[indeks]

    def searcher(self, indeks, model):
        k = (indeks, model)
        if k not in self._searcher:
            s = IndexSearcher(self.reader(indeks))
            s.setSimilarity(MODEL[model]())
            self._searcher[k] = s
        return self._searcher[k]

    def _dok(self, s, docid):
        try:
            return s.storedFields().document(docid)   # Lucene 9.5+
        except AttributeError:
            return s.doc(docid)

    def cari(self, query, model="bm25", indeks="custom", k=10, sinonim=False, bobot=None):
        if indeks == "baseline":
            q = QueryParser(FIELD, self._std).parse(QueryParser.escape(query))
        else:
            bobot = bobot or bobot_query(query, sinonim)
            if not bobot:
                return []
            q = _query(bobot)
        s = self.searcher(indeks, model)
        hasil = []
        for rank, sd in enumerate(s.search(q, k).scoreDocs, 1):
            d = self._dok(s, sd.doc)
            hasil.append({"rank": rank, "id": d.get("id"), "judul": d.get("judul"), "url": d.get("url"),
                          "sumber": d.get("sumber"), "cuplikan": d.get("cuplikan"), "skor": float(sd.score)})
        return hasil

    def posting(self, term, indeks="custom", maks=10):
        # posting list satu term: (id dokumen, frekuensi), plus df dan total frekuensi koleksi
        r = self.reader(indeks)
        t = Term(FIELD, term)
        out = []
        pe = MultiTerms.getTermPostingsEnum(r, FIELD, BytesRef(term))
        if pe is not None:
            s = self.searcher(indeks, "bm25")
            while len(out) < maks and pe.nextDoc() != DocIdSetIterator.NO_MORE_DOCS:
                out.append((self._dok(s, pe.docID()).get("id"), pe.freq()))
        return {"term": term, "df": r.docFreq(t), "ctf": r.totalTermFreq(t), "posting": out}

    def _docid(self, id_):
        hit = self.searcher("custom", "bm25").search(TermQuery(Term("id", id_)), 1).scoreDocs
        if len(hit) == 0:
            raise KeyError(f"id tidak ada di indeks: {id_}")
        return hit[0].doc

    def _idf(self, r, t):
        return math.log((r.numDocs() + 1) / (r.docFreq(Term(FIELD, t)) + 1)) + 1

    def _vektor(self, r, docid):
        # vektor tf-idf dokumen dari term vector Lucene, dinormalisasi L2
        try:
            tv = r.termVectors().get(docid, FIELD)   # Lucene 9.5+
        except AttributeError:
            tv = r.getTermVector(docid, FIELD)
        te = tv.iterator()
        # di PyLucene, next() milik antarmuka BytesRefIterator, jadi TermsEnum perlu di-cast dulu
        it = te if hasattr(te, "next") else BytesRefIterator.cast_(te)
        v = {}
        while True:
            b = it.next()
            if b is None:
                break
            t = b.utf8ToString()
            v[t] = (1 + math.log(te.totalTermFreq())) * self._idf(r, t)
        return _l2(v)

    def rocchio(self, query, relevan, nonrelevan=(), alpha=1.0, beta=0.75, gamma=0.15, term_baru=10):
        # q_baru = alpha*q0 + beta*rata2(relevan) - gamma*rata2(nonrelevan); hanya bobot positif dipakai
        r = self.reader("custom")
        q0 = _l2({t: (1 + math.log(c)) * self._idf(r, t) for t, c in Counter(pre(query)).items()})
        baru = Counter({t: alpha * w for t, w in q0.items()})
        for ids, koef in ((relevan, beta), (nonrelevan, -gamma)):
            vs = [self._vektor(r, self._docid(i)) for i in ids]
            for v in vs:
                for t, w in v.items():
                    baru[t] += koef * w / len(vs)
        positif = {t: w for t, w in baru.items() if w > 0}
        pilih = {t: w for t, w in positif.items() if t in q0}   # term query asli selalu dipertahankan
        extra = sorted(((t, w) for t, w in positif.items() if t not in q0), key=lambda x: -x[1])[:term_baru]
        pilih.update(extra)
        return pilih

def attach():
    # panggil di awal setiap eksekusi skrip Streamlit (thread berbeda-beda) sebelum memakai Lucene
    lucene.getVMEnv().attachCurrentThread()
