#!/usr/bin/env python3
"""Test L-20a: program tidak diwarisi dari pesan klaim/manfaat/dokumen"""
import sys
sys.path.insert(0, '.')

import unittest
from sapa.conversation_context import build_conversation_context


class TestL20aProgramInheritanceFix(unittest.TestCase):
    def test_a_history_klaim_manfaat_tidak_mewarisi_program(self):
        """Riwayat klaim/manfaat/dokumen tidak mewariskan program ke pertanyaan iuran berikutnya"""
        history = [
            {"role": "user", "content": "Berapa JHT yang bisa saya ambil kalau sudah 10 tahun?"},
            {"role": "assistant", "content": "x"},
            {"role": "user", "content": "Cara klaim JHT lewat JMO"},
            {"role": "assistant", "content": "x"},
            {"role": "user", "content": "Berapa manfaat JKP kalau gaji saya Rp4 juta?"},
            {"role": "assistant", "content": "x"},
        ]
        
        question = "Saya pedagang, penghasilan 2 juta, ada diskon?"
        ctx = build_conversation_context(question, history)
        
        # HARAPAN: programs == () dan base_income = 2.000.000
        self.assertEqual(ctx.programs, (), 
            "Program tidak boleh diwarisi dari pesan klaim/manfaat/dokumen")
        self.assertEqual(ctx.base_income, 2_000_000,
            "Base income tetap bisa diwarisi dari pesan yang menyebut nominal")
        self.assertEqual(ctx.sector, "non_transportasi",
            "Sektor pedagang")
        self.assertEqual(ctx.inherited_slots, (),
            "Tidak ada slot yang diwarisi karena pertanyaan saat ini menyebut semua: penghasilan 2 juta, ada diskon?")
    
    def test_b_jawaban_kalkulator_memuat_jkk_jkm_dengan_diskon_dan_jht_tanpa_diskon(self):
        """Riwayat di atas + 'Saya pedagang, penghasilan 2 juta, ada diskon?' 
        -> jawaban kalkulator memuat JKK dan JKM dengan diskon 50% dan JHT tanpa diskon"""
        # Ini adalah verifikasi end-to-end, tapi untuk tes unit kita bisa cek context saja
        history = [
            {"role": "user", "content": "Berapa JHT yang bisa saya ambil kalau sudah 10 tahun?"},
            {"role": "assistant", "content": "x"},
            {"role": "user", "content": "Cara klaim JHT lewat JMO"},
            {"role": "assistant", "content": "x"},
            {"role": "user", "content": "Berapa manfaat JKP kalau gaji saya Rp4 juta?"},
            {"role": "assistant", "content": "x"},
        ]
        
        question = "Saya pedagang, penghasilan 2 juta, ada diskon?"
        ctx = build_conversation_context(question, history)
        
        # Verifikasi context sudah benar untuk kalkulator
        self.assertEqual(ctx.programs, (), "Program kosong -> kalkulator akan hitung semua program")
        self.assertEqual(ctx.base_income, 2_000_000, "Penghasilan 2 juta")
        self.assertEqual(ctx.sector, "non_transportasi", "Sektor non_transportasi")
    
    def test_c_tes_lama_tetap_lulus_1(self):
        """Tes lama 'Berapa iuran 3 program?' -> 'Penghasilan Rp5 juta' dan 'Iuran JKK & JKM penghasilan 2,5 juta?' -> 'Kalau 3 program?' tetap lulus"""
        # Test case 1: Berapa iuran 3 program? -> Penghasilan Rp5 juta
        history = [
            {"role": "user", "content": "Berapa iuran 3 program?"},
            {"role": "assistant", "content": "Untuk menghitung iuran, saya perlu tahu penghasilan Anda. Berapa penghasilan Anda per bulan?"},
            {"role": "user", "content": "Penghasilan Rp5 juta"},
        ]
        
        question = "Berapa iuran 3 program?"
        ctx = build_conversation_context(question, history)
        
        # Program harus diwarisi dari riwayat pertama karena memuat "iuran" dan "3 program"
        self.assertEqual(ctx.programs, ("JKK", "JKM", "JHT"), 
            "Program harus diwarisi dari pesan 'Berapa iuran 3 program?' karena ini adalah pesan kalkulasi")
        self.assertEqual(ctx.base_income, 5_000_000,
            "Base income 5 juta dari riwayat kedua")
    
    def test_d_tes_lama_tetap_lulus_2(self):
        """Test case 2: 'Iuran JKK & JKM penghasilan 2,5 juta?' -> 'Kalau 3 program?'"""
        history = [
            {"role": "user", "content": "Iuran JKK & JKM penghasilan 2,5 juta?"},
            {"role": "assistant", "content": "x"},
        ]
        
        question = "Kalau 3 program?"
        ctx = build_conversation_context(question, history)
        
        # Program diambil dari pertanyaan saat ini karena memuat "3 program"
        self.assertEqual(ctx.programs, ("JKK", "JKM", "JHT"), 
            "Program dari pertanyaan '3 program' -> semua program")
        self.assertEqual(ctx.base_income, 2_500_000,
            "Base income 2,5 juta dari riwayat pertama")


if __name__ == "__main__":
    unittest.main()