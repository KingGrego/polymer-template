#!/usr/bin/env python3
"""Buat subtitle untuk index.html dari transkrip Whisper (waktu per kata).

Langkah:
  1. Transkripsi narasi dengan Whisper:
       whisper assets/narasi.wav --model small --language Indonesian \
         --word_timestamps True --output_format json --output_dir assets \
         --initial_prompt "Contoh video HyperFrames. FFmpeg, Whisper, HyperFrames, HTML, MP4."
       mv assets/narasi.json assets/narasi.whisper.json
  2. Jalankan script ini:  python3 buat-subtitle.py
     Blok di antara penanda SUBTITLE:START dan SUBTITLE:END di index.html diganti.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRANSCRIPT = ROOT / "assets" / "narasi.whisper.json"
INDEX = ROOT / "index.html"

# Kata yang salah didengar Whisper (narasi dibuat dengan TTS ber-aksen Spanyol).
# Kunci: tuple kata hasil Whisper (tanpa tanda baca), nilai: kata yang benar.
KOREKSI = {
    ("mendiadi",): "menjadi",
    ("di", "adi"): "jadi",
}

MAKS_KATA = 5        # kata per baris subtitle
JEDA_PECAH = 0.35    # jeda (detik) antar kata yang memaksa baris baru
SISA_TAMPIL = 0.4    # baris tetap tampil sesudah kata terakhirnya selesai


def ambil_kata():
    data = json.loads(TRANSCRIPT.read_text())
    kata = []
    for seg in data["segments"]:
        for w in seg["words"]:
            kata.append({"t": w["word"].strip(), "s": w["start"], "e": w["end"], "seg": seg["id"]})
    return kata


def bersih(t):
    return re.sub(r"[^\w]", "", t).lower()


def terapkan_koreksi(kata):
    hasil, i = [], 0
    while i < len(kata):
        for kunci, ganti in KOREKSI.items():
            n = len(kunci)
            if tuple(bersih(w["t"]) for w in kata[i : i + n]) == kunci:
                akhir = re.search(r"[^\w]*$", kata[i + n - 1]["t"]).group(0)
                hasil.append({**kata[i], "t": ganti + akhir, "e": kata[i + n - 1]["e"]})
                i += n
                break
        else:
            hasil.append(kata[i])
            i += 1
    return hasil


def pecah_baris(kata):
    baris, kini = [], []
    for w in kata:
        if kini and (
            len(kini) >= MAKS_KATA
            or w["seg"] != kini[-1]["seg"]
            or w["s"] - kini[-1]["e"] > JEDA_PECAH
            or kini[-1]["t"].endswith((".", "!", "?"))
            or (len(kini) >= 3 and kini[-1]["t"].endswith(","))
        ):
            baris.append(kini)
            kini = []
        kini.append(w)
    if kini:
        baris.append(kini)
    return baris


def ke_html(baris):
    out = []
    for i, b in enumerate(baris):
        mulai = b[0]["s"]
        selesai = b[-1]["e"] + SISA_TAMPIL
        if i + 1 < len(baris):
            selesai = min(selesai, baris[i + 1][0]["s"])
        spans = " ".join(
            f'<span class="w" data-ws="{w["s"]:.2f}" data-we="{w["e"]:.2f}">{html.escape(w["t"])}</span>'
            for w in b
        )
        out.append(
            f'      <div id="cap-{i + 1}" class="clip cap" data-start="{mulai:.2f}" '
            f'data-duration="{selesai - mulai:.2f}" data-track-index="1">'
            f'<div class="line">{spans}</div></div>'
        )
    return "\n".join(out)


def main():
    baris = pecah_baris(terapkan_koreksi(ambil_kata()))
    teks = INDEX.read_text()
    pola = re.compile(r"(<!-- SUBTITLE:START[^\n]*-->\n).*?(\s*<!-- SUBTITLE:END -->)", re.S)
    if not pola.search(teks):
        raise SystemExit("Penanda SUBTITLE:START/END tidak ditemukan di index.html")
    teks = pola.sub(lambda m: m.group(1) + ke_html(baris) + m.group(2), teks)
    INDEX.write_text(teks)
    for b in baris:
        print(f'{b[0]["s"]:6.2f}  {" ".join(w["t"] for w in b)}')


if __name__ == "__main__":
    main()
