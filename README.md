# Search Engine Resep Masakan Nusantara

UAS Praktikum Penelusuran Informasi, Universitas Syiah Kuala.

**Anggota kelompok**

| Nama | NPM |
|---|---|
| (Muhammad Sidqi Hanif) | (240810701096) |
| (Muhammad Hafidz) | (240810701052) |
| (Fachraja Ramadhan Sukma) | (2408107010105) |
| (Ahmad Zikri Pasya) | (2408107010103) |

## Deskripsi

Mesin pencari untuk resep masakan Nusantara. Korpus dikumpulkan sendiri dengan crawling dari Cookpad dan Resepkoki (719 resep unik, syarat minimal 500). Dokumen diproses dengan pipeline preprocessing buatan sendiri (pembersihan takaran, stopword domain resep, stemming Sastrawi), diindeks dengan Apache Lucene (PyLucene), lalu dua model retrieval dibandingkan: **BM25** dan **LM Dirichlet**, dengan baseline BM25 + StandardAnalyzer.

Fitur: custom preprocessing, indexing dan posting list, query expansion dengan kamus sinonim (20 kelompok), relevance feedback Rocchio, evaluasi (P@10, Recall, F1, MAP), dan antarmuka pencarian.

Seluruh pekerjaan ada di satu notebook: `UAS_Search_Engine_Resep_Nusantara.ipynb`.

## Isi repositori

```
UAS_Search_Engine_Resep_Nusantara.ipynb   notebook utama (bagian 1 sampai 16)
README.md
requirements.txt                          dibuat otomatis oleh notebook (bagian 16)
preprocess.py                             dibuat otomatis oleh notebook (bagian 6)
data/
  korpus_mentah.json                      korpus mentah (judul, isi, URL, sumber)
  korpus_bersih.json                      korpus hasil preprocessing
  duplicate_report.json / .csv            laporan duplicate checking
  duplicate_bukti_tambahan.json           uji sanity dan 10 pasangan paling mirip
  duplicate_top_pairs.csv
index/                                    indeks Lucene (custom dan baseline), dibuat ulang oleh notebook
evaluasi/
  query_uji.json                          10 query uji
  qrels_form.csv                          form penilaian relevansi (diisi manual)
  hasil_evaluasi.csv                      tabel perbandingan
  grafik_evaluasi.png
```

Folder `index/` bisa dibuat ulang kapan saja dari `data/`, jadi tidak perlu di-commit ke GitHub.

## Peta isi notebook

| Bagian | Isi | Butuh PyLucene |
|---|---|---|
| 1 sampai 5 | Konfigurasi, crawling Cookpad dan Resepkoki | Tidak |
| 6 | Preprocessing (`preprocess.py`) | Tidak |
| 7 | Duplicate checking dan buktinya | Tidak |
| 8 | Simpan korpus mentah dan bersih | Tidak |
| 9 sampai 12 | Indexing Lucene, kelas `Mesin`, dua model, baseline, posting list | **Ya** |
| 13 | Query expansion dan Rocchio | **Ya** |
| 14 | Evaluasi (ada langkah manual) | **Ya** |
| 15 | Antarmuka pencarian | **Ya** |
| 16 | Cek deliverable dan `requirements.txt` | Tidak |

## Dependencies

- Python 3.10 atau 3.11 (PyLucene dibangun dengan JCC, versi 3.12 ke atas sering bermasalah karena `distutils` dihapus)
- Java JDK 11 atau lebih baru
- PyLucene 9.x atau 10.x (dibangun manual, tidak lewat pip)
- Paket Python: `requests`, `beautifulsoup4`, `lxml`, `Sastrawi`, `tqdm`, `scikit-learn`, `pandas`, `numpy`, `matplotlib`, `ipywidgets`, `jupyter`

Paket Python (selain PyLucene) dipasang oleh sel pertama notebook, dan daftarnya juga ada di `requirements.txt`.

## Instalasi PyLucene

PyLucene tidak bisa dipasang dengan `pip install`, dan di Google Colab sangat merepotkan. Pakai **salah satu** cara di bawah. Perintahnya adalah garis besar; kalau ada yang berbeda dengan file `INSTALL` di dalam tarball PyLucene, ikuti file `INSTALL` tersebut.

### Cara A: WSL (Ubuntu) atau Linux

```bash
sudo apt update
sudo apt install -y build-essential default-jdk ant python3-dev python3-venv python3-setuptools git
export JAVA_HOME=$(dirname $(dirname $(readlink -f $(which javac))))

# 1. virtual environment (pakai Python 3.10 atau 3.11)
python3 -m venv ~/venv-lucene
source ~/venv-lucene/bin/activate
pip install --upgrade pip setuptools wheel

# 2. unduh PyLucene dari https://lucene.apache.org/pylucene/ (pilih tarball terbaru), lalu
tar xzf pylucene-*.tar.gz
cd pylucene-*/

# 3. bangun dan pasang JCC
cd jcc
JCC_JDK=$JAVA_HOME python setup.py build
JCC_JDK=$JAVA_HOME python setup.py install
cd ..

# 4. edit Makefile: isi PREFIX_PYTHON (isi dengan $HOME/venv-lucene), ANT, PYTHON, JCC, NUM_FILES
#    (contoh baris yang ada di komentar Makefile untuk Linux), lalu
make
make test
make install
```

Cek berhasil atau belum:

```bash
python -c "import lucene; lucene.initVM(); print(lucene.VERSION)"
```

### Cara B: Docker

Cari image PyLucene yang sudah jadi. Setahu kami `coady/pylucene` di Docker Hub, tapi cek dulu masih tersedia dan versinya.

```bash
docker run -it --rm -v "$PWD":/work -w /work -p 8888:8888 coady/pylucene bash
pip install jupyter requests beautifulsoup4 lxml Sastrawi tqdm scikit-learn pandas numpy matplotlib ipywidgets
```

### Cara C: Elasticsearch

Alternatif resmi dari soal, tetapi kode bagian 9 sampai 15 di notebook ini ditulis untuk PyLucene, jadi pindah ke Elasticsearch berarti menulis ulang bagian tersebut.

## Cara menjalankan notebook

Jalankan Jupyter **dari environment yang berisi PyLucene**, supaya kernel notebook memakai Python yang sama.

```bash
source ~/venv-lucene/bin/activate
pip install jupyter ipykernel
python -m ipykernel install --user --name pylucene --display-name "Python (PyLucene)"
jupyter lab
```

Buka `UAS_Search_Engine_Resep_Nusantara.ipynb`, lalu pilih kernel **Python (PyLucene)**.

### Jalur 1: dari awal (crawling sendiri)

1. Jalankan sel bagian 1 sampai 8 secara berurutan. Crawling memakan waktu sekitar 5 sampai 10 menit dan hasilnya disimpan bertahap di folder `data/`, jadi kalau terputus cukup jalankan ulang selnya (akan melanjutkan dari cache).
2. Lanjut ke bagian 9 sampai 15.

### Jalur 2: memakai korpus yang sudah ada (tidak perlu crawling ulang)

Pakai jalur ini kalau satu anggota sudah melakukan crawling dan membagikan folder `data/`.

1. Salin folder `data/` ke folder yang sama dengan notebook.
2. Jalankan hanya sel berikut, berurutan:
   - sel `%pip install` (bagian awal)
   - sel impor (sel kode kedua)
   - sel konfigurasi di bagian 1 (mendefinisikan `DATA_DIR`)
   - sel `%%writefile preprocess.py` di bagian 6
3. Lanjut jalankan dari bagian 9 sampai 15.

Dengan jalur ini bagian 7 dan 8 (duplicate checking dan simpan korpus) tidak ikut dijalankan, jadi pastikan `data/` yang dibagikan sudah berisi `korpus_mentah.json`, `korpus_bersih.json`, dan file duplicate report.

### Langkah manual penilaian relevansi (bagian 14)

Notebook akan berhenti di sel hitung evaluasi sampai penilaian diisi. Ini disengaja karena soal mewajibkan judgment manual.

1. Jalankan sel pembuat pool. Hasilnya `evaluasi/qrels_form.csv`.
2. Buka file itu di Excel atau LibreOffice, bagi barisnya ke 4 anggota, lalu isi kolom `relevan` dengan `1` (resep sesuai maksud query) atau `0`. Nilai berdasarkan isi resep, bukan urutan atau skor.
3. Simpan sebagai CSV (jangan ubah nama kolom), lalu jalankan sel hitung evaluasi.

Sel pembuat pool tidak akan menimpa form yang sudah ada. Jangan mengubah `TIMPA_FORM` menjadi `True` kalau form sudah mulai diisi.

Periksa juga `QUERY_UJI` di bagian 14. Query yang tidak punya dokumen relevan di korpus akan dilewati dengan peringatan, jadi ganti dengan query lain sebelum membuat form.

## Cara menjalankan search engine

Setelah bagian 9 sampai 10 selesai (indeks terbentuk), jalankan sel bagian 15. Muncul antarmuka:

1. Ketik query, misalnya `rendang daging sapi`.
2. Pilih metode: BM25, LM Dirichlet, atau BM25 baseline (StandardAnalyzer).
3. Centang query expansion kalau ingin memakai sinonim (hanya berlaku untuk metode custom).
4. Klik **Cari**. Hasil menampilkan peringkat, judul yang bisa diklik ke sumber, skor, sumber, dan potongan isi dengan kata query di-highlight.

## Contoh query dan hasil

(Isi bagian ini setelah notebook dijalankan di korpus asli: tempel 2 sampai 3 contoh query beserta 3 hasil teratas dari tiap metode, dan screenshot antarmuka.)

## Hasil evaluasi

(Tempel tabel dari `evaluasi/hasil_evaluasi.csv` setelah penilaian selesai.)

| Konfigurasi | P@10 | Recall | F1 | MAP |
|---|---|---|---|---|
| BM25 + custom | | | | |
| LM Dirichlet + custom | | | | |
| BM25 + StandardAnalyzer (baseline) | | | | |
| BM25 + custom + sinonim | | | | |

Catatan metode: P, Recall, dan F1 dihitung pada top-10, MAP pada top-15. Recall dihitung terhadap dokumen relevan hasil pooling (gabungan top-15 semua konfigurasi), bukan seluruh korpus.

## Masalah yang sering muncul

| Gejala | Penyebab dan solusi |
|---|---|
| `ImportError: PyLucene belum terpasang` | Kernel notebook bukan yang berisi PyLucene. Pilih kernel **Python (PyLucene)** dan restart. |
| `FileNotFoundError: data/korpus_mentah.json` | Bagian 8 belum dijalankan atau folder `data/` belum disalin ke folder notebook. |
| `ModuleNotFoundError: preprocess` | Sel `%%writefile preprocess.py` (bagian 6) belum dijalankan. |
| `Masih ada N baris belum dinilai` | Kolom `relevan` di `qrels_form.csv` belum terisi 0 atau 1 seluruhnya. |
| Widget bagian 15 tidak muncul | Jalankan `pip install ipywidgets`, lalu restart kernel. Di JupyterLab lama mungkin perlu `jupyter labextension install @jupyter-widgets/jupyterlab-manager`. |
| Hasil indeks terasa lama (tidak berubah) | Setelah mengubah `preprocess.py` atau korpus, jalankan ulang bagian 8, lalu sel indexing di bagian 10. |
| Crawling terputus atau kena blokir (403) | Naikkan `DELAY` di bagian 1 dan jalankan ulang sel crawling. Hormati server, jangan menaikkan `MAX_WORKERS`. |

## Catatan desain

- **Preprocessing identik untuk indexing dan query.** Token hasil `preprocess.py` diindeks dengan `WhitespaceAnalyzer`, dan query diproses fungsi yang sama.
- **Dua model dari kelas similarity berbeda:** `BM25Similarity` ($k_1=1.2$, $b=0.75$) dan `LMDirichletSimilarity` ($\mu=250$, lebih kecil dari bawaan Lucene karena dokumen resep pendek).
- **Rocchio** memakai term vector dari indeks Lucene, dengan $\alpha=1.0$, $\beta=0.75$, $\gamma=0.15$.
- **Korpus** diperoleh mandiri lewat crawling (bukan dataset siap pakai), dengan pemeriksaan duplikat tiga lapis: URL, hash isi, dan kemiripan TF-IDF cosine dengan ambang 95%.
