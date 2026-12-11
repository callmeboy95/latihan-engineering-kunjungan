import csv
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import median


ROOT = Path(__file__).resolve().parent
WIB = timezone(timedelta(hours=7))

LAYANAN = {
    nama.casefold(): nama
    for nama in (
        "Pendaftaran", "Laboratorium", "Radiologi",
        "Farmasi", "Konsultasi Umum", "Fisioterapi",
    )
}


def rapikan(teks):
    teks = unicodedata.normalize("NFKC", teks or "")
    teks = "".join(c for c in teks if unicodedata.category(c) != "Cf")
    return " ".join(teks.split())

def baca_zona(teks):
    teks = teks.strip().upper()
    jam_lokal = {"WIB": 7, "WITA": 8, "WIT": 9}

    if teks in jam_lokal:
        return timezone(timedelta(hours=jam_lokal[teks]))

    cocok = re.fullmatch(r"(?:UTC)?([+-])(\d{1,2})(?::(\d{2}))?", teks)
    if not cocok:
        return None

    jam = int(cocok[2])
    menit = int(cocok[3] or 0)
    if jam > 23 or menit > 59:
        return None

    offset = timedelta(hours=jam, minutes=menit)
    return timezone(offset if cocok[1] == "+" else -offset)


def baca_waktu(teks, zona):
    teks = teks.strip()
    if not re.match(r"^\d{4}-\d\d-\d\d[T ]\d\d:\d\d", teks):
        return None

    try:
        waktu = datetime.fromisoformat(teks)
    except ValueError:
        return None

    return waktu if waktu.tzinfo else waktu.replace(tzinfo=zona)


def baca_biaya(teks):
    cocok = re.fullmatch(
        r"(?:Rp\s*)?(\d{1,3}(?:\.\d{3})+|\d+)(,\d+)?",
        teks.strip(),
        re.IGNORECASE,
    )
    if not cocok:
        return None

    angka = (cocok[1] + (cocok[2] or "")).replace(".", "").replace(",", ".")
    nilai = Decimal(angka)
    return nilai if nilai <= 50_000_000 else None

def periksa(baris, layanan, peserta):
    zona = baca_zona(baris["zona"])
    selesai = baca_waktu(baris["selesai"], zona)

    if selesai is None:
        return "selesai_kosong", None

    mulai = baca_waktu(baris["mulai"], zona)
    durasi = None

    if mulai and mulai.tzinfo and selesai.tzinfo:
        durasi = selesai - mulai

        if durasi < timedelta(0):
            return "durasi_negatif", None

        if durasi > timedelta(days=1):
            return "durasi_tidak_wajar", None

    if layanan is None:
        return "layanan_tidak_dikenal", None

    biaya = baca_biaya(baris["biaya"])
    if biaya is None:
        return "biaya_tidak_valid", None

    if durasi is None or not peserta or not baris["id_kunjungan"].strip():
        return "lainnya", None

    menit = -(-durasi // timedelta(minutes=1))
    tanggal = mulai.astimezone(WIB).date().isoformat()
    return None, (menit, biaya, tanggal)

def buat_laporan(baris_csv):
    terlihat = set()
    peserta_unik = set()
    durasi_layanan = defaultdict(list)
    biaya_layanan = defaultdict(Decimal)
    per_tanggal = Counter()
    ditolak = []
    dibaca = 0
    dobel = 0

    for baris in baris_csv:
        dibaca += 1
        layanan = LAYANAN.get(rapikan(baris["layanan"]).casefold())
        peserta = rapikan(baris["id_peserta"]).replace(" ", "").upper()
        kode = baris["id_kunjungan"]

        if kode in terlihat:
            dobel += 1
            continue

        terlihat.add(kode)
        alasan, hasil = periksa(baris, layanan, peserta)

        if alasan:
            ditolak.append({"id_kunjungan": kode, "alasan": alasan})
            continue

        menit, biaya, tanggal = hasil
        peserta_unik.add(peserta)
        durasi_layanan[layanan].append(menit)
        biaya_layanan[layanan] += biaya
        per_tanggal[tanggal] += 1

    ringkasan = []
    for nama, menit in sorted(durasi_layanan.items()):
        total_biaya = biaya_layanan[nama].quantize(Decimal("1"), ROUND_HALF_UP)
        ringkasan.append({
            "layanan": nama,
            "kunjungan": len(menit),
            "durasi_total_menit": sum(menit),
            "durasi_median_menit": median(menit),
            "biaya_total": int(total_biaya),
        })

    return {
        "baris_dibaca": dibaca,
        "baris_dobel_dibuang": dobel,
        "kunjungan_valid": sum(per_tanggal.values()),
        "peserta_unik": len(peserta_unik),
        "ditolak": sorted(ditolak, key=lambda item: item["id_kunjungan"]),
        "per_layanan": ringkasan,
        "per_tanggal": [
            {"tanggal": tanggal, "kunjungan": jumlah}
            for tanggal, jumlah in sorted(per_tanggal.items())
        ],
    }


if __name__ == "__main__":
    with (ROOT / "data/kunjungan.csv").open(
        encoding="utf-8-sig", newline=""
    ) as sumber:
        laporan = buat_laporan(csv.DictReader(sumber))

    (ROOT / "OUTPUT.json").write_text(
        json.dumps(laporan, indent=2) + "\n", encoding="utf-8"
    )
    print(f"OUTPUT.json tersimpan. {laporan['kunjungan_valid']} kunjungan valid.")
    