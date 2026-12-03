# Search Engine Resep Masakan Nusantara

Project UAS Praktikum Penelusuran Informasi – Universitas Syiah Kuala.

Aplikasi ini merupakan mesin pencari resep masakan Nusantara yang dibangun menggunakan Python, Streamlit, dan Apache Lucene (PyLucene). Sistem memungkinkan pengguna mencari resep berdasarkan kata kunci, membandingkan metode retrieval, menggunakan query expansion, serta mencoba relevance feedback.

## Anggota Kelompok

| Nama | NPM |
|---|---|
| Muhammad Sidqi Hanif | 240810701096 |
| Muhammad Hafidz | 240810701052 |
| Fachraja Ramadhan Sukma | 2408107010105 |
| Ahmad Zikri Pasya | 2408107010103 |

## 1. Deskripsi Proyek

Search Engine Resep Masakan Nusantara dibuat untuk membantu pengguna menemukan resep berdasarkan kata kunci yang dimasukkan.

Korpus dikumpulkan melalui proses crawling dari situs resep, kemudian dilakukan preprocessing, pengecekan duplikasi, indexing, dan pencarian menggunakan Apache Lucene.

**Jumlah korpus saat ini: 476 resep unik.**

Jumlah tersebut merupakan hasil data yang tersedia saat ini dan belum mencapai target minimal 500 dokumen.

## 2. Teknologi yang Digunakan

- Python
- Streamlit
- Apache Lucene melalui PyLucene
- Pandas dan NumPy
- Scikit-learn
- Sastrawi
- BeautifulSoup
- Docker

## 3. Fitur Aplikasi

1. **Pencarian Resep**  
   Pengguna dapat memasukkan kata kunci untuk menemukan resep yang sesuai.

2. **BM25 Custom Preprocessing**  
   Menggunakan BM25 dengan preprocessing yang dibuat sendiri.

3. **LM Dirichlet**  
   Menggunakan model Language Model dengan smoothing Dirichlet.

4. **BM25 Baseline**  
   Digunakan sebagai pembanding dengan StandardAnalyzer.

5. **Query Expansion**  
   Memperluas kata pencarian menggunakan kelompok sinonim.

6. **Relevance Feedback Rocchio**  
   Pengguna dapat menandai hasil relevan dan tidak relevan untuk memperbaiki pencarian berikutnya.

7. **Perbandingan Metode**  
   Menampilkan hasil pencarian dari tiga konfigurasi retrieval.

8. **Evaluasi**  
   Menampilkan hasil evaluasi yang tersimpan dalam file CSV dan grafik.

## 4. Alur Sistem

1. Crawling data resep dari situs sumber.
2. Mengumpulkan judul, deskripsi, bahan, langkah memasak, dan informasi sumber.
3. Melakukan pengecekan duplikasi.
4. Melakukan preprocessing teks.
5. Membuat indeks menggunakan Apache Lucene.
6. Memproses query pengguna dengan preprocessing yang sama.
7. Melakukan pencarian menggunakan model retrieval.
8. Menampilkan hasil pencarian berdasarkan skor relevansi.

## 5. Preprocessing

Tahapan preprocessing yang digunakan meliputi:

- Cleaning: menghapus HTML, URL, emoji, angka, dan informasi takaran yang tidak diperlukan.
- Case folding: mengubah teks menjadi huruf kecil.
- Tokenization: memecah teks menjadi token.
- Stopword removal: menghapus kata umum dan stopword khusus resep.
- Stemming: mengubah kata menjadi bentuk dasarnya menggunakan Sastrawi.

Preprocessing diterapkan pada dokumen dan query agar proses pencarian menggunakan bentuk token yang konsisten.

## 6. Metode Information Retrieval

### BM25

Menggunakan parameter:
- k1 = 1.2
- b = 0.75

### Language Model Dirichlet

Menggunakan parameter:
- μ (mu) = 250

### BM25 Baseline

Menggunakan BM25 dengan StandardAnalyzer sebagai pembanding terhadap preprocessing custom.

### Query Expansion

Menggunakan kamus sinonim yang terdiri dari 20 kelompok untuk memperluas kata pencarian.

### Rocchio Relevance Feedback

Menggunakan pendekatan relevance feedback dengan parameter:
- Alpha = 1.0
- Beta = 0.75
- Gamma = 0.15

## 7. Struktur Repository

```text
Information-Retrieval-ProjectKLP4/
│
├── data/
│   ├── korpus_mentah.json
│   ├── korpus_bersih.json
│   └── file laporan pengecekan duplikasi
│
├── evaluasi/
│   ├── query_uji.json
│   ├── qrels_form.csv
│   ├── hasil_evaluasi.csv
│   └── grafik_evaluasi.png
│
├── index/
│
├── UAS_Kelompok4_Praktikum PI_A.ipynb
├── app.py
├── mesin_lucene.py
├── preprocess.py
├── Dockerfile
├── requirements.txt
└── README.md
```

Folder indeks dapat dibuat kembali melalui proses indexing. File data dan evaluasi digunakan sesuai ketersediaannya di repository.

## 8. Cara Menjalankan Aplikasi

### Persyaratan

- Docker Desktop
- Git
- Repository proyek

### Clone Repository

```bash
git clone https://github.com/Fachraja/Information-Retrieval-ProjectKLP4.git
```

Masuk ke folder proyek:

```bash
cd Information-Retrieval-ProjectKLP4
```

### Build Docker Image

```bash
docker build -t resep-nusantara .
```

### Menjalankan Streamlit

```bash
docker run -d --name resep-app -p 8501:8501 -v "${PWD}:/work" -w /work --entrypoint streamlit resep-nusantara run app.py --server.address=0.0.0.0
```

Buka aplikasi melalui browser:

```text
http://localhost:8501
```

Jika container sudah pernah dibuat, jalankan kembali menggunakan:

```bash
docker start resep-app
```

Untuk menghentikan aplikasi:

```bash
docker stop resep-app
```

## 9. Evaluasi Sistem

Evaluasi menggunakan beberapa metrik:

- Precision@10 (P@10)
- Recall
- F1-Score
- Mean Average Precision (MAP)

Penilaian relevansi dokumen dilakukan secara manual melalui file qrels. Hasil evaluasi kemudian disimpan ke `evaluasi/hasil_evaluasi.csv` dan ditampilkan pada aplikasi.

Catatan: Recall dihitung berdasarkan dokumen relevan hasil pooling, bukan seluruh dokumen dalam korpus.

## 10. Keterbatasan Proyek

Beberapa keterbatasan yang masih terdapat pada pengembangan sistem:

1. Jumlah korpus saat ini sebanyak 476 resep unik, sehingga belum memenuhi target minimal 500 dokumen.
2. Proses crawling dapat mengalami kendala akses dari situs sumber.
3. Kualitas informasi resep bergantung pada hasil ekstraksi halaman sumber.
4. Penilaian relevansi masih membutuhkan proses manual.
5. Hasil evaluasi bergantung pada kelengkapan dan ketepatan penilaian qrels.

## 11. Kesimpulan

Proyek ini menghasilkan aplikasi mesin pencari resep masakan Nusantara dengan memanfaatkan Apache Lucene dan Streamlit. Sistem telah menerapkan preprocessing teks, indexing, beberapa metode retrieval, query expansion, relevance feedback, serta tampilan evaluasi.

Pengembangan selanjutnya dapat difokuskan pada penambahan jumlah korpus, peningkatan kualitas hasil crawling, dan penyempurnaan evaluasi agar hasil pencarian semakin baik.
