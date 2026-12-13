# 🛰️ Jago Maninjau Extractor

**Otomatisasi Digitasi Geospasial Keramba Jaring Apung (KJA) di Danau Maninjau Berbasis *Instance Segmentation* dan *Sliding Window* pada Citra GeoTIFF**

![Python](https://img.shields.io/badge/Python-3.11.3-blue?logo=python&logoColor=white)
![Model](https://img.shields.io/badge/Model-YOLO11m--Seg-00FFFF?logo=yolo&logoColor=black)
![GUI](https://img.shields.io/badge/GUI-CustomTkinter-2B5B84)
![GIS](https://img.shields.io/badge/GIS-Rasterio%20%7C%20GeoPandas%20%7C%20Shapely-2E8B57)
![Purpose](https://img.shields.io/badge/Purpose-Academic%20Research%20Only-orange)

---

## 📌 Tentang Proyek

**Jago Maninjau Extractor** adalah aplikasi desktop berbasis Python yang dikembangkan untuk mengotomatisasi proses ekstraksi dan digitasi batas poligon **Keramba Jaring Apung (KJA)** dari citra satelit beresolusi sangat tinggi berformat **GeoTIFF**. 

Sistem ini dirancang untuk mendukung pemantauan tata ruang perairan dan inventarisasi daya dukung lingkungan **Danau Maninjau, Kabupaten Agam, Sumatera Barat** (sejalan dengan amanat Peraturan Presiden Nomor 60 Tahun 2021 tentang Penyelamatan Danau Prioritas Nasional), dengan menggantikan proses digitasi manual yang lambat dan rentan terhadap perbedaan persepsi antar-operator (*inter-operator variability*).

---

## ✨ Fitur Utama & Alur Pemrosesan

1. **Pembacaan Raster Bertahap (*Overlapping Sliding Window*)**
   Memecah citra GeoTIFF berdimensi besar secara efisien menggunakan `Rasterio` ke dalam subcitra berukuran $640 \times 640$ piksel dengan langkah pergeseran (*stride*) 550 piksel (*overlap* 90 piksel) tanpa membebani kapasitas memori (RAM).
2. **Segmentasi *Instance* & Penyaringan Derau**
   Mendeteksi tiap rangkaian KJA menggunakan bobot terlatih **`YOLO11m-Seg`** (`retina_masks=True`), disertai penyaringan komponen terhubung (*Connected Components*) berbasis OpenCV untuk mengeliminasi pecahan piksel (*noise*) di dalam satu lapisan *masking*.
3. **Rekonstruksi Poligon Spasial (*Overlap Merging*)**
   Memetakan kontur piksel lokal ke koordinat global dan menyatukan kembali fragmen objek yang terpotong pada batas *window* maupun duplikasi bersarang (*nested overlap* $> 75\%$ dan irisan tepi $\ge 75$ piksel) menggunakan operasi geometri `Shapely`.
4. **Proyeksi Geospasial & Ekspor Multi-Format**
   Mengonversi poligon ke sistem referensi koordinat geografis **`EPSG:4326` (WGS 84)** dan menghitung luas fisik aktual ($\text{m}^2$) pada proyeksi metrik **`EPSG:32747` (UTM Zona 47S)**, lalu mengekspor hasilnya ke format **GeoJSON**, **CSV (WKT)**, dan visualisasi **PNG**.
5. **Antarmuka Desktop Responsif**
   Dibangun menggunakan `CustomTkinter` dengan pemisahan *background thread* sehingga jendela aplikasi tetap responsif dan mampu menampilkan *progress bar* serta pratinjau segmentasi tiap *window* secara *real-time*.

---

## 📊 Ringkasan Kinerja Sistem

Berdasarkan pengujian pada citra uji Danau Maninjau berukuran $7.197 \times 8.203$ piksel ($\text{GSD} \approx 0,277\text{ meter/piksel}$, mencakup 301 rangkaian KJA acuan):

| Metrik Evaluasi | Capaian Sistem | Keterangan |
| :--- | :---: | :--- |
| **Presisi Segmentasi (`mAP@50` / `mAP@50-95`)** | **91,31% / 73,27%** | Evaluasi pada 80 citra uji (*unseen data*) |
| **Akurasi Posisi Spasial (`RMSE` Centroid)** | **0,155 meter** | Pergeseran di bawah ukuran 1 piksel citra uji |
| **Galat Estimasi Luas per *Instance* ($E_A$)** | **8,93%** | Tingkat kesesuaian luas geometri **91,07%** |
| **Rasio Kuantitas Pasca-Rekonstruksi ($R_C$)** | **0,9734** | **293** objek terdeteksi dari **301** objek aktual |
| **Efisiensi Waktu Pemrosesan (*End-to-End*)** | **9,29 menit** | **5,58× lebih cepat** dibanding rata-rata digitasi manual |

---

## 📁 Struktur Direktori

```text
final_thesis_project/
├── app.py                      # Antarmuka pengguna desktop (CustomTkinter GUI)
├── engine.py                   # Mesin utama sliding window, inferensi, rekonstruksi & ekspor GIS
├── paths.py                    # Manajemen jalur direktori dan aset model
├── augmentation_dataset.py     # Skrip augmentasi citra dan label poligon dataset latih
├── white_box_testing.py        # Skrip pengujian unit Basis Path Testing (T1–T8)
├── model/
│   └── best.pt                 # Bobot model terlatih YOLO11m-Seg
├── requirements.txt            # Daftar dependensi dan versi pustaka Python
├── .gitignore                  # Pengecualian berkas environment dan raster besar
└── README.md                   # Dokumentasi proyek
```

*(Catatan: Direktori citra raster mentah `FINAL GEOTIFF/` tidak disertakan di dalam repositori karena ukuran berkas melebihi batas unggah Git dan mengikuti ketentuan penggunaan citra).*

---

## 🚀 Instalasi dan Cara Menjalankan

### 1. Kloning Repositori & Siapkan *Virtual Environment*
```bash
git clone [https://github.com/USERNAME_KAMU/NAMA_REPO_KAMU.git](https://github.com/USERNAME_KAMU/NAMA_REPO_KAMU.git)
cd NAMA_REPO_KAMU

python -m venv venv
# Aktivasi di Windows:
venv\Scripts\activate
```

### 2. Instal Dependensi
```bash
pip install -r requirements.txt
```

### 3. Jalankan Aplikasi Desktop
```bash
python app.py
```

### 4. Jalankan Pengujian Logika (*White Box Testing*)
```bash
python white_box_testing.py
```

---

## 🧩 Pustaka & Kerangka Kerja Pihak Ketiga

Pengembangan sistem ini memanfaatkan pustaka sumber terbuka berikut:
* **Ultralytics (`YOLO11-Seg`)** & **PyTorch** — Pelatihan dan inferensi model *instance segmentation*.
* **Rasterio** — Pembacaan metadata geospasial, transformasi *affine*, dan pemotongan raster bertahap.
* **GeoPandas** & **Shapely** — Manipulasi geometri poligon, proyeksi CRS, dan ekspor data spasial.
* **OpenCV (`cv2`)** & **NumPy** — Pemrosesan array citra, penyaringan *connected components*, dan ekstraksi kontur.
* **CustomTkinter** — Pembangunan antarmuka aplikasi desktop modern berbasis Python.

---

## ⚖️ Penafian Akademik & Penggunaan Data (*Disclaimer*)

1. **Tujuan Non-Komersial:** Perangkat lunak, bobot model, dan seluruh kode sumber dalam repositori ini disusun **murni untuk kepentingan penelitian akademik** sebagai bagian dari Tugas Akhir/Skripsi pada **Program Studi Informatika, Universitas Adzkia**, dan **tidak diperuntukkan bagi penggunaan komersial**.
2. **Atribusi Citra Sumber:** Citra satelit beresolusi tinggi yang digunakan selama tahap eksperimen dan pengujian penelitian ini bersumber dari platform **Google Earth Pro** semata-mata untuk keperluan riset pendidikan dan analisis ilmiah non-komersial sesuai ketentuan penggunaan wajar (*fair use* / *academic research*). Berkas citra asli tidak didistribusikan ulang secara publik pada repositori ini.

---

## 👤 Penulis

* **Nama:** Muhammad Fajri
* **Program Studi:** Informatika — Universitas Adzkia, Padang
* **Topik Penelitian:** *Computer Vision*, *Remote Sensing*, dan Sistem Informasi Geografis (SIG)