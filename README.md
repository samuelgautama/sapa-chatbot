# SAPA — Chatbot Akuisisi Peserta BPU BPJS Ketenagakerjaan

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLM_API-f55036)

**SAPA** adalah chatbot berbasis **RAG (Retrieval-Augmented Generation)** untuk membantu mahasiswa magang
USU di BPJS Ketenagakerjaan Cabang Medan Kota menjawab pertanyaan calon peserta **Bukan Penerima Upah (BPU)**
di lapangan: program, iuran, promo, pendaftaran, dan klaim. Jawaban diambil dari dokumen di folder `data/`,
bukan dari ingatan model.

> **Status:** versi stabil. Kualitas jawaban sudah diuji lewat 161 tes otomatis dan pengujian jawaban nyata.
> Chatbot ini alat bantu internal, bukan sumber hukum. Untuk keputusan penting, arahkan ke petugas
> BPJS Ketenagakerjaan.

---

## Daftar Isi
1. [Fitur](#fitur)
2. [Cara kerja](#cara-kerja)
3. [Struktur folder](#struktur-folder)
4. [Instalasi](#instalasi)
5. [Menjalankan aplikasi](#menjalankan-aplikasi)
6. [Memperbarui isi chatbot](#memperbarui-isi-chatbot)
7. [Tes dan evaluasi](#tes-dan-evaluasi)
8. [Batasan yang perlu diketahui](#batasan-yang-perlu-diketahui)
9. [Troubleshooting](#troubleshooting)

---

## Fitur

- **Tanya jawab berbasis dokumen (RAG).** Pencarian semantik di 13 dokumen pengetahuan, dijawab oleh LLM
  `openai/gpt-oss-20b` lewat Groq. Bila sumber tidak cukup relevan, chatbot menolak menebak dan mengarahkan
  ke narahubung.
- **Kalkulator iuran BPU yang pasti (tanpa LLM).** JKK 1%, JKM Rp6.800 tetap, JHT 2%, dengan dasar penghasilan
  minimal Rp1.000.000. Nominal di bawah minimum ditolak. Angka di atas minimum dihitung apa adanya.
  Nominal ambigu seperti "1 juta 500" ditanyakan ulang.
- **Promo diskon 50% untuk JKK dan JKM** (JHT tidak didiskon), dengan periode berbeda per sektor
  (transportasi dan non-transportasi). Chatbot mengecek tanggal hari ini, sehingga diskon berhenti
  otomatis setelah periodenya lewat.
- **Jawaban tetap (baku)** untuk pertanyaan yang sangat sering dan harus persis: cara daftar BPU lewat
  mahasiswa magang, cara klaim JHT (umum, lewat JMO, lewat Lapak Asik).
- **Ingatan percakapan yang aman.** Dasar penghasilan dan sektor boleh dipakai dari pesan sebelumnya,
  tetapi program tidak diwarisi dari pertanyaan klaim atau manfaat, dan nominal ambigu tidak disimpan.
  Slot yang diwarisi selalu diberitahukan ke pengguna.
- **Penjaga privasi.** NIK, nomor kartu, dan data sensitif disensor sebelum masuk riwayat atau dikirim ke LLM.
  Pertanyaan di luar topik BPJS Ketenagakerjaan ditolak dengan sopan.
- **Antarmuka Streamlit** dengan tombol salin jawaban, tampilan jawaban bertahap, pilihan tema terang/gelap,
  aksi cepat (misalnya Identifikasi), dan batas 1 pesan per 9 detik per sesi (`RATE_LIMIT_SECONDS` di `app.py`).

## Cara kerja

Setiap pertanyaan melewati urutan berikut:

1. **Privacy guard** — sensor data sensitif.
2. **Small talk dan klarifikasi** — sapaan, pertanyaan yang kurang jelas.
3. **Deteksi maksud** — kalkulator, jawaban tetap, atau tanya jawab dokumen.
4. **Pencarian FAISS** — ambil 8 kandidat (`RETRIEVAL_K`), urutkan ulang secara leksikal, pakai 3 teratas (`TOP_K`).
5. **Gerbang keyakinan** — bila skor relevansi di bawah `MIN_RELEVANCE_SCORE` (0,55), jawaban ditolak atau
   diselamatkan hanya bila kecocokan kata kunci kuat.
6. **Kalkulator** (angka dihitung kode, bukan model) atau **LLM** (menjawab dari konteks yang ditemukan).
7. **Sanitasi** jawaban sebelum ditampilkan.

Catatan penting: model LLM yang dipakai cukup kecil dan sering menyalin kalimat dari konteks. Karena itu
kualitas jawaban paling ditentukan oleh **isi dan struktur dokumen di `data/`**. Perbaikan yang paling efektif
biasanya mengubah dokumen (judul berbentuk pertanyaan, satu topik muat dalam satu chunk), bukan menambah aturan prompt.

## Struktur folder

```
app.py                      Aplikasi Streamlit (titik masuk)
sapa/
  chatbot.py                Pipeline RAG, system prompt, jawaban tetap
  calculator.py             Kalkulator iuran dan deteksi sektor/program
  conversation_context.py   Slot percakapan (penghasilan, program, sektor)
  retrieval_utils.py        Bantuan pencarian dan pertanyaan lanjutan
  privacy_guard.py          Sensor data sensitif
  promo_config.py           Periode promo (sumber tunggal)
  contacts_config.py        Narahubung program magang
  ui/theme.py               CSS dan skrip tampilan
data/                       Dokumen pengetahuan (.txt)
vector_store/               Indeks FAISS hasil ingest (dibuat oleh scripts.ingest)
scripts/
  ingest.py                 Membangun indeks dari data/
  check_index_fresh.py      Mendeteksi indeks yang basi
  evaluate.py               Evaluasi retrieval, privasi, kalkulator
  run_quality_scenarios.py  Skenario percakapan kualitas
tests/                      Tes pytest (161 tes)
evaluation/                 Dataset evaluasi
docs/                       Catatan dan laporan audit kualitas (riwayat)
experiments/archive/        Skrip eksperimen kalibrasi skor (arsip)
```

## Instalasi

Butuh **Python 3.10+** dan **API key Groq** (gratis di <https://console.groq.com/keys>).

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
cp .env.example .env           # Windows: copy .env.example .env
```

Buka `.env` dan isi `GROQ_API_KEY`. **Jangan pernah membagikan atau meng-commit file `.env`.**
Variabel opsional untuk kalibrasi: `MIN_RELEVANCE_SCORE` (default 0.55), `RESCUE_MIN_LEXICAL` (0.20),
`RESCUE_MIN_SEMANTIC` (0.10).

Untuk menjalankan tes, pasang juga `pip install -r requirements-dev.txt`.

## Menjalankan aplikasi

```bash
streamlit run app.py
```

Folder `vector_store/` sudah disertakan. Saat pertama kali dijalankan, model embedding
`paraphrase-multilingual-MiniLM-L12-v2` diunduh dari Hugging Face (butuh internet satu kali).

## Memperbarui isi chatbot

**Mengubah atau menambah dokumen pengetahuan**
1. Edit atau tambahkan file `.txt` di `data/`. Tulis judul bagian (`##`) dalam bentuk pertanyaan yang
   mungkin ditanyakan pengguna, dan usahakan satu topik muat dalam sekitar 800 karakter.
2. Bangun ulang indeks, lalu uji:
   ```bash
   python -m scripts.ingest
   python -m scripts.check_index_fresh      # memeriksa; "record" di belakangnya mencatat manifest
   python -m pytest -q
   ```
3. Commit juga isi `vector_store/` agar sama dengan `data/`.

**Memperbarui promo** (lakukan sebelum periode berakhir)
1. Ubah `PROMO_PERIODS` di `sapa/promo_config.py`. Periode saat ini: transportasi 2026-01-01 s.d. 2027-03-31,
   non-transportasi 2026-04-01 s.d. 2026-12-31.
2. Samakan teks promo di `data/`, lalu `python -m scripts.ingest`.
3. Periksa konsistensi: `python -m sapa.promo_config --check`.

**Mengganti narahubung**: edit `sapa/contacts_config.py` saja.

## Tes dan evaluasi

```bash
python -m pytest -q                         # 161 tes otomatis
python -m scripts.evaluate                  # retrieval hit@k, privasi, kalkulator (tanpa LLM)
python -m scripts.evaluate --with-llm       # ditambah uji jawaban LLM (butuh GROQ_API_KEY)
python -m scripts.run_quality_scenarios     # skenario percakapan kualitas
```

Hasil evaluasi disimpan di `evaluation_results.json` (tidak di-commit). Uji otomatis tidak menggantikan
pengecekan manual: setelah mengubah data atau prompt, tanyakan sendiri beberapa pertanyaan nyata.

## Batasan yang perlu diketahui

- **Rp1.000.000 adalah batas minimum dasar penghasilan**, bukan angka tetap. Penghasilan di atasnya dihitung apa adanya.
- **Tarif Jakon** untuk proyek di atas Rp100 juta mengikuti tarif per tingkat di situs resmi. Contoh angka belum
  dikonfirmasi petugas, sehingga bot mengarahkan ke e-Jakon.
- **Angka MLT (simulasi cicilan KPR/PRP/PUMP) dan manfaat JKP** bersumber dari materi referensi. Cocokkan dengan brosur
  resmi bila dipakai untuk keputusan.
- **Jawaban LLM kadang bervariasi**, terutama pada percakapan panjang. Gunakan tombol "+ Baru" (obrolan baru) bila jawaban terasa
  terbawa topik sebelumnya.
- **Promo non-transportasi berakhir 2026-12-31.** Setelah itu bot menghitung tanpa diskon kecuali periode diperbarui.
- Pencarian memakai model embedding kecil. Pertanyaan yang sangat berbeda dari kata-kata di dokumen bisa gagal ditemukan.
- Peringatan "skor relevansi di luar rentang 0-1" di log bisa muncul pada pertanyaan yang jauh dari isi dokumen
  (jarak L2 melebihi √2). Ini tidak berbahaya karena gerbang keyakinan menolaknya.

## Troubleshooting

| Masalah | Solusi |
| --- | --- |
| "GROQ_API_KEY belum diatur" | Pastikan `.env` ada di folder utama dan `GROQ_API_KEY` terisi. |
| Gagal memuat vector store | Jalankan `python -m scripts.ingest`. |
| Peringatan indeks basi | Dokumen `data/` berubah setelah indeks dibuat. Jalankan `python -m scripts.ingest`. |
| Jawaban kurang relevan | Perbaiki dokumen di `data/` (judul berbentuk pertanyaan, topik ringkas), lalu ingest ulang dan tes. |
| Start lambat pertama kali | Model embedding sedang diunduh dari Hugging Face. Berikutnya memakai cache lokal. |
| Diskon tidak muncul | Cek `PROMO_PERIODS` di `sapa/promo_config.py` dan tanggal sistem. |