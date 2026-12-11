import json
import re
from decimal import Decimal, ROUND_HALF_UP

from laporan import ROOT


TOPIK = {
    "antrean": r"\b(?:antre\w*|antri\w*|menunggu\w*|nunggu|tunggu|dipanggil|pelayanan cepat)\b",
    "biaya": r"\b(?:biaya|kasir|tarif|harga|bayar|kembalian|tagihan)\b",
    "petugas": r"\b(?:petugas\w*|satpam|perawat|dokter)\b",
    "fasilitas": r"\b(?:toilet|kursi|ruang tunggu|parkir|ac|lift|mesin)\b",
}
KONTEKS_TUNGGU = TOPIK["antrean"] + r"|\bberdiri\b"
ANGKA = r"(?:\d+(?:[,.]\d+)?|setengah|satu|dua puluh|dua|tiga)"
NILAI_KATA = {
    "setengah": "0.5", "satu": "1", "dua puluh": "20", "dua": "2", "tiga": "3"
}
DURASI = re.compile(rf"\b({ANGKA})(?:\s*[-–]\s*({ANGKA})|-an)?\s+(jam|menit)\b")
RENTANG_JAM = re.compile(
    r"\bjam (\d{1,2})[.:](\d{2})\s+(?:sampai|hingga)\s+(\d{1,2})[.:](\d{2})"
)
PEMISAH = (
    r",\s+(?!(?:tidak sampai|sekitar|kurang dari)\b)|[;!?]|\.(?!\d)"
    r"|\btapi\b|\blalu\b|\bdan\s+(?=dilayani\b)"
)
KONTAK = re.compile(
    r"(?:^|\b(?:tolong|mohon)\s+)(?:hubungi|kabari|telepon)\b|"
    r"\b(?:mohon|mau|ingin|minta|tolong)\s+(?:dihubungi|dikabari|ditelepon)\b"
)
NEGASI = re.compile(r"\b(?:tidak (?:perlu|usah|ingin|mau|keberatan)|jangan)\b")


def pilih_topik(teks):
    posisi = []
    for nama, pola in TOPIK.items():
        cocok = re.search(pola, teks)
        if cocok:
            posisi.append((cocok.start(), nama))
    return min(posisi)[1] if posisi else "lainnya"


def waktu_tunggu(teks):
    for bagian in re.split(PEMISAH, teks):
        if not re.search(KONTEKS_TUNGGU, bagian):
            continue

        jam = RENTANG_JAM.search(bagian)
        if jam:
            h1, m1, h2, m2 = map(int, jam.groups())
            if max(h1, h2) < 24 and max(m1, m2) < 60:
                return (60 * (h2 - h1) + m2 - m1) % 1440

        cocok = list(DURASI.finditer(bagian))
        if cocok:
            total = Decimal(0)
            for durasi in cocok:
                angka = durasi[2] or durasi[1]
                nilai = Decimal(NILAI_KATA.get(angka, angka).replace(",", "."))
                total += nilai * (60 if durasi[3] == "jam" else 1)
            return int(total.quantize(Decimal("1"), ROUND_HALF_UP))
    return None


def minta_kontak(teks):
    for kalimat in re.split(r"[.!?;]|\btapi\b", teks):
        kalimat = kalimat.strip()
        cocok = KONTAK.search(kalimat)
        if cocok and not NEGASI.search(kalimat[:cocok.start()]):
            return True
    return False


def ekstrak(catatan):
    teks = catatan["teks"].casefold()
    return {
        "id_catatan": catatan["id_catatan"],
        "waktu_tunggu_menit": waktu_tunggu(teks),
        "topik": pilih_topik(teks),
        "minta_dihubungi": minta_kontak(teks),
    }


def baca_jsonl(nama):
    with (ROOT / "data" / nama).open(encoding="utf-8") as sumber:
        return [json.loads(baris) for baris in sumber if baris.strip()]


def evaluasi(hasil, label):
    prediksi = {item["id_catatan"]: item for item in hasil}
    atribut = ["waktu_tunggu_menit", "topik", "minta_dihubungi"]
    benar = dict.fromkeys(atribut, 0)
    tepat = 0

    for target in label:
        kode = target["id_catatan"]
        item = prediksi[kode]
        tepat += all(item[k] == target[k] for k in atribut)

        for k in atribut:
            benar[k] += item[k] == target[k]
            if item[k] != target[k]:
                print(f"{kode} {k} | prediksi {item[k]} | label {target[k]}")

    for k in atribut:
        print(f"{k} {benar[k]}/{len(label)}")
    print(f"Semua atribut cocok {tepat}/{len(label)}")


if __name__ == "__main__":
    hasil = [ekstrak(item) for item in baca_jsonl("catatan.jsonl")]
    (ROOT / "OUTPUT_B.json").write_text(
        json.dumps(hasil, indent=2) + "\n", encoding="utf-8"
    )
    print(f"OUTPUT_B.json tersimpan. {len(hasil)} catatan.")
    evaluasi(hasil, baca_jsonl("catatan_label.jsonl"))
    