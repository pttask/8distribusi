# Lab Distribusi Probabilitas (Flask)

- app.py : rute web dan AI
- dist.py : rumus 8 distribusi
- templates/index.html, public/ : tampilan (warna di :root pada style.css)

## Jalankan lokal
    pip install -r requirements.txt
    export GEMINI_API_KEY=...      (PowerShell: $env:GEMINI_API_KEY="...")
    python app.py
Buka http://127.0.0.1:5000

## Deploy Vercel
1. Unggah isi folder ke GitHub.
2. vercel.com > Add New > Project > impor. Build command dibiarkan kosong.
3. Tambahkan Environment Variable GEMINI_API_KEY, lalu Deploy.

API key gratis: aistudio.google.com > Get API key, tanpa mengaktifkan billing.
Kuota gratis terbatas, dan Google dapat memakai isi permintaan untuk meningkatkan produknya.
Endpoint AI bersifat publik, jadi pengunjung lain ikut memakai kuota Anda.
Jika model tidak tersedia, ganti lewat Environment Variable GEMINI_MODEL (mis. gemini-3.5-flash-lite).

## Tema
Tampilan memakai tema Rhombus (lisensi di THEME_LICENSE); pertahankan kredit di footer.
public/style.css sudah hasil kompilasi, jadi Vercel tidak perlu build. Ubah warna di src/style.css (bagian @theme), lalu:
    npm i --no-save tailwindcss @tailwindcss/cli @hummingbirdui/hummingbird
    npx @tailwindcss/cli -i src/style.css -o public/style.css --minify
Setelah itu hapus package.json/node_modules yang terbentuk sebelum diunggah ke GitHub.
