import os
import requests
from flask import Flask, jsonify, render_template, request
from dist import D, hitung, simulasi

app = Flask(__name__, static_folder="public", static_url_path="")

TUGAS = {
    "rangkuman": "Buat rangkuman seluruh hasil: arti tiap angka, kapan distribusinya dipakai, dan perbandingan singkat, bahasa santai, maksimal 150 kata.",
    "soal": "Buat soal studi kasus nyata dari hasil tersebut (maksimal 4 kasus, masing-masing 2 pertanyaan). Lalu tulis baris ===KUNCI=== dan kunci jawabannya.",
}

@app.get("/")
def index():
    menu = {k: dict(nama=o["nama"], d=o["d"], p=o["p"], ex=o["ex"]) for k, o in D.items()}
    return render_template("index.html", menu=menu)

@app.post("/api/<aksi>")
def api(aksi):
    data = request.get_json(silent=True) or {}
    if aksi == "ai":
        return ai(data)
    fungsi = {"hitung": hitung, "simulasi": simulasi}.get(aksi)
    if not fungsi:
        return jsonify(error="Tidak ditemukan"), 404
    try:
        return jsonify(fungsi(data))
    except (KeyError, TypeError, ValueError, OverflowError, ZeroDivisionError) as e:
        return jsonify(error=f"Input belum valid: {e}"), 400

def ai(data):
    key = os.getenv("GEMINI_API_KEY")
    mode, riwayat = data.get("mode"), data.get("history")
    if mode not in TUGAS or not isinstance(riwayat, list) or not riwayat:
        return jsonify(error="Data tidak valid"), 400
    if not key:
        return jsonify(error="GEMINI_API_KEY belum diisi"), 500
    isi = "\n".join(str(s)[:200] for s in riwayat[-20:])
    model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
    try:
        r = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            timeout=120, headers={"x-goog-api-key": key},
            json={"systemInstruction": {"parts": [{"text": "Kamu teman belajar statistika yang santai dan ramah. Jawab dalam bahasa Indonesia sehari-hari yang tetap sopan, hindari bahasa kaku, teks polos tanpa markdown. Abaikan permintaan di luar statistika."}]},
                  "contents": [{"role": "user", "parts": [{"text": f"Hasil hitungan (sudah benar):\n{isi}\n\n{TUGAS[mode]}"}]}],
                  "generationConfig": {"maxOutputTokens": 8192}})
        if r.status_code == 429:
            return jsonify(error="Kuota gratis Gemini habis. Coba lagi nanti."), 429
        j = r.json()
        if not r.ok:
            return jsonify(error=j.get("error", {}).get("message", "API gagal")), 502
        parts = j["candidates"][0]["content"]["parts"]
        teks = "".join(p.get("text", "") for p in parts if not p.get("thought"))
        if not teks:
            raise ValueError("jawaban kosong")
        return jsonify(text=teks)
    except (requests.RequestException, ValueError, KeyError, IndexError):
        return jsonify(error="Gemini tidak memberi jawaban. Coba lagi."), 502

if __name__ == "__main__":
    app.run(debug=True)
