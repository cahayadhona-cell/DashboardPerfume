# Perfume Analytics Dashboard

Dashboard interaktif untuk eksplorasi dataset parfum menggunakan Streamlit.

## Isi repository

- `app.py` — aplikasi dashboard Streamlit.
- `perfume_cleaned.csv` — dataset hasil cleaning yang digunakan aplikasi.
- `requirements.txt` — daftar library Python.
- `*.ipynb` — notebook Google Colab (opsional, untuk dokumentasi proses analisis).

## Menjalankan di laptop

1. Install Python 3.10 atau lebih baru.
2. Buka terminal di folder project.
3. Install dependency:

   ```bash
   pip install -r requirements.txt
   ```

4. Jalankan dashboard:

   ```bash
   streamlit run app.py
   ```

5. Buka alamat lokal yang muncul di terminal (biasanya http://localhost:8501).

## Deploy ke Streamlit Community Cloud

1. Upload `app.py`, `perfume_cleaned.csv`, dan `requirements.txt` ke repository GitHub.
2. Buka https://share.streamlit.io/ dan login dengan GitHub.
3. Pilih **Create app**.
4. Pilih repository, branch `main`, dan file utama `app.py`.
5. Klik **Deploy**.

Pastikan nama file CSV persis `perfume_cleaned.csv` dan berada satu folder dengan `app.py`.

## Catatan privasi

Jika repository dibuat **Public**, dataset CSV juga dapat diakses publik. Jangan unggah data pribadi, rahasia, atau berlisensi terbatas.
