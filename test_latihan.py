import unittest
from laporan import buat_laporan


def contoh(**ubah):
    baris = {
        "id_kunjungan": "T1",
        "id_peserta": "P1",
        "layanan": "Farmasi",
        "mulai": "2027-03-02 08:00:00",
        "selesai": "2027-03-02 08:12:40",
        "zona": "WIB",
        "biaya": "Rp 25.000",
    }
    baris.update(ubah)
    return baris


class TesLaporan(unittest.TestCase):
    def test_bulat_ke_atas(self):
        hasil = buat_laporan([contoh()])
        self.assertEqual(hasil["per_layanan"][0]["durasi_total_menit"], 13)

    def test_duplikat_sebelum_validasi(self):
        hasil = buat_laporan([contoh(selesai=""), contoh()])
        self.assertEqual(hasil["baris_dobel_dibuang"], 1)
        self.assertEqual(hasil["kunjungan_valid"], 0)
        self.assertEqual(hasil["ditolak"][0]["alasan"], "selesai_kosong")

    def test_offset_dan_tanggal(self):
        baris = contoh(
            mulai="2027-03-02T00:00:00+08:00",
            selesai="2027-03-02T00:30:00+07:00",
        )
        hasil = buat_laporan([baris])
        self.assertEqual(hasil["per_layanan"][0]["durasi_total_menit"], 90)
        self.assertEqual(hasil["per_tanggal"][0]["tanggal"], "2027-03-01")

    def test_prioritas(self):
        hasil = buat_laporan([contoh(selesai="-", biaya="-1", layanan="Parkir")])
        self.assertEqual(hasil["ditolak"][0]["alasan"], "selesai_kosong")

    def test_median_normalisasi_dan_biaya(self):
        dua = contoh(
            id_kunjungan="T2",
            id_peserta=" p1 ",
            layanan=" FARMASI ",
            selesai="2027-03-02 08:10:00",
            biaya="1.500,00",
        )
        hasil = buat_laporan([contoh(), dua])
        layanan = hasil["per_layanan"][0]
        self.assertEqual(hasil["peserta_unik"], 1)
        self.assertEqual(layanan["durasi_median_menit"], 11.5)
        self.assertEqual(layanan["biaya_total"], 26500)
        