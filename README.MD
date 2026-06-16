# 🌿 PlantVision AI

PlantVision AI adalah aplikasi desktop berbasis Deep Learning yang digunakan untuk mendeteksi penyakit pada daun tanaman dari gambar yang diunggah oleh pengguna.

Aplikasi ini dibangun menggunakan Python, TensorFlow, Tkinter (ttkbootstrap), serta Large Language Model (LLM) untuk memberikan penjelasan mengenai penyebab dan solusi berdasarkan hasil prediksi.

---

## ✨ Fitur

* Upload gambar daun tanaman
* Prediksi penyakit tanaman menggunakan model Deep Learning
* Menampilkan tingkat keyakinan (confidence score)
* Penjelasan penyebab penyakit menggunakan LLM
* Rekomendasi solusi penanganan tanaman
* Tampilan GUI modern menggunakan ttkbootstrap
* Validasi format gambar
* Toast Notification
* Reset gambar
* Integrasi Knowledge Base (RAG JSON)

---

## 🛠️ Teknologi

* Python 3.11
* TensorFlow
* NumPy
* Pillow
* ttkbootstrap
* OpenCV
* Python Dotenv
* Requests
* Groq API

---

## 📂 Struktur Project

```text
PlantVision-AI/
│
├── app.py
├── requirements.txt
│
├── Models/
│   └── plant_disease_model.keras
│
├── assets/
│   └── landingimg.png
│
├── config/
│   └── .env
│
├── data/
│   ├── prompt.json
│   └── rag.json
│
├── font/
│   ├── PlayFair/
│   └── ScienceGothic/
│
└── README.md
```

---

## 🚀 Instalasi

Clone repository:

```bash
git clone https://github.com/difarkry/PlantVision-AI.git
cd PlantVision-AI
```

Buat Virtual Environment:

```bash
python -m venv .venv
```

Aktivasi Virtual Environment:

Windows:

```bash
.venv\Scripts\activate
```

Linux / MacOS:

```bash
source .venv/bin/activate
```

Install dependency:

```bash
pip install -r requirements.txt
pip install tensorflow
```

---

## 🔑 Konfigurasi API

Buat file:

```text
config/.env
```

Isi:

```env
GROQ_API_KEY=YOUR_API_KEY
```

---

## ▶️ Menjalankan Aplikasi

```bash
python app.py
```

---

## 🧠 Model Deep Learning

Model yang digunakan:

* TensorFlow / Keras
* MobileNetV2 Transfer Learning
* Input Shape: 128 x 128 x 3

Kelas yang didukung:

* Pepper Bell Bacterial Spot
* Pepper Bell Healthy
* Potato Early Blight
* Potato Late Blight
* Potato Healthy
* Tomato Bacterial Spot
* Tomato Early Blight
* Tomato Late Blight
* Tomato Leaf Mold
* Tomato Septoria Leaf Spot
* Tomato Spider Mites
* Tomato Target Spot
* Tomato Yellow Leaf Curl Virus
* Tomato Mosaic Virus
* Tomato Healthy

---

## 📸 Cara Penggunaan

1. Klik Upload
2. Pilih gambar daun tanaman
3. Klik Mulai Prediksi
4. Tunggu proses analisis
5. Lihat hasil prediksi dan tingkat keyakinan
6. Baca penyebab dan solusi yang diberikan AI

---

## 📄 Lisensi

Project ini dibuat untuk tujuan pembelajaran, penelitian, dan pengembangan portofolio di bidang Artificial Intelligence dan Computer Vision.

---

## 👨‍💻 Developer

Diodisius Farhell Kristya

Teknik Informatika - UNISNU Jepara

Fokus bidang:
* Data Science
* Machine Learning
* Deep Learning
* Computer Vision
* Artificial Intelligence
