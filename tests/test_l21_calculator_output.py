#!/usr/bin/env python3
"""Test L-21: rapikan keluaran kalkulator (judul ganda, label sektor, catatan promo)"""
import sys
sys.path.insert(0, '.')

import unittest
from datetime import date
from unittest.mock import patch
from sapa.calculator import build_calculation_response, calculate_bpu_contribution, promo_status, PROMO_PERIODS
from sapa.conversation_context import build_conversation_context


class TestL21CalculatorOutputCleanup(unittest.TestCase):
    def test_a_jawaban_dua_opsi_judul_muncul_sekali(self):
        """Jawaban dua opsi memuat 'Simulasi Iuran BPU' tepat 1 kali dan 'Dasar penghasilan' tepat 1 kali"""
        from sapa.chatbot import build_calculation_response as bcr
        from sapa.calculator import get_promo_unknown_sector_note
        two_programs = calculate_bpu_contribution(2_000_000, ("JKK", "JKM"), discount_jkk_jkm=False)
        three_programs = calculate_bpu_contribution(2_000_000, ("JKK", "JKM", "JHT"), discount_jkk_jkm=False)
        
        # L-21b: Catatan promo ditambahkan SEKALI di akhir, bukan per opsi
        promo_note_text = get_promo_unknown_sector_note()
        
        response = (
            "## Simulasi Iuran BPU\n\n"
            f"Dasar penghasilan: **{two_programs.base_income}**\n\n"
            "**2 program — JKK + JKM**\n\n"
            + bcr(two_programs, show_header=False, include_promo_note=False)
            + "\n\n**3 program — JKK + JKM + JHT**\n\n"
            + bcr(three_programs, show_header=False, include_promo_note=False)
            + promo_note_text
        )
        
        self.assertEqual(response.count("## Simulasi Iuran BPU"), 1,
            "Judul '## Simulasi Iuran BPU' harus muncul tepat 1 kali")
        self.assertEqual(response.count("### Simulasi Iuran BPU"), 0,
            "Tidak boleh ada '### Simulasi Iuran BPU' di sub-opsi (show_header=False)")
        self.assertEqual(response.count("Dasar penghasilan:"), 1,
            "Label 'Dasar penghasilan' harus muncul tepat 1 kali")
        # L-21b: Pastikan catatan promo muncul tepat 1 kali pada jawaban dua opsi
        self.assertEqual(response.count("Harga di atas belum memakai diskon"), 1,
            "Catatan promo harus muncul tepat 1 kali pada jawaban dua opsi")
    
    def test_b_jawaban_satu_opsi_tetap_memuat_judul(self):
        """Jawaban satu opsi tetap memuat judul 1 kali"""
        result = calculate_bpu_contribution(2_000_000, ("JKK", "JKM"), discount_jkk_jkm=False)
        response = build_calculation_response(result)
        
        self.assertEqual(response.count("### Simulasi Iuran BPU"), 1,
            "Judul '### Simulasi Iuran BPU' harus muncul tepat 1 kali")
        self.assertEqual(response.count("Dasar penghasilan:"), 1,
            "Label 'Dasar penghasilan' harus muncul tepat 1 kali")
    
    def test_c_label_sektor_non_transportasi(self):
        """Teks status promo tidak memuat 'non_transportasi', memuat 'non-transportasi'"""
        # Test promo_status dengan sektor non_transportasi
        status, eligible = promo_status(sector="non_transportasi", on_date=date(2026, 12, 1))
        
        self.assertNotIn("non_transportasi", status,
            "Status tidak boleh memuat 'non_transportasi' (underscore)")
        self.assertIn("non-transportasi", status,
            "Status harus memuat 'non-transportasi' (dash)")
        self.assertTrue(eligible, "Promo harus aktif untuk non-transportasi pada 2026-12-01")
    
    def test_d_catatan_promo_muncul_bila_sektor_tidak_diketahui_dan_promo_aktif(self):
        """Sektor tidak diketahui + promo aktif -> baris catatan muncul"""
        result = calculate_bpu_contribution(2_000_000, ("JKK", "JKM"), discount_jkk_jkm=False)
        response = build_calculation_response(result, sector_unknown=True, promo_active=True)
        
        self.assertIn("Harga di atas belum memakai diskon", response,
            "Catatan promo harus muncul bila sektor tidak diketahui dan promo aktif")
        self.assertIn("sebutkan sektor (transportasi atau non-transportasi)", response,
            "Catatan harus menyebutkan cara mendapatkan diskon")
    
    def test_e_catatan_promo_tidak_muncul_bila_sektor_diketahui(self):
        """Sektor diketahui -> catatan promo tidak muncul"""
        result = calculate_bpu_contribution(2_000_000, ("JKK", "JKM"), discount_jkk_jkm=False)
        response = build_calculation_response(result, sector_unknown=False, promo_active=True)
        
        self.assertNotIn("Harga di atas belum memakai diskon", response,
            "Catatan promo tidak boleh muncul bila sektor sudah diketahui")
    
    def test_f_catatan_promo_tidak_muncul_bila_tanggal_di_luar_periode(self):
        """Tanggal di luar semua periode promo -> catatan tidak muncul"""
        result = calculate_bpu_contribution(2_000_000, ("JKK", "JKM"), discount_jkk_jkm=False)
        response = build_calculation_response(result, sector_unknown=True, promo_active=False)
        
        self.assertNotIn("Harga di atas belum memakai diskon", response,
            "Catatan promo tidak boleh muncul bila tidak ada periode promo aktif")
    
    def test_g_angka_tes_lama_tidak_berubah(self):
        """Angka (JKK, JKM, JHT, total) pada tes lama tidak berubah"""
        # Test dengan angka yang sudah diketahui dari tes lama
        result_2prog = calculate_bpu_contribution(2_000_000, ("JKK", "JKM"), discount_jkk_jkm=False)
        result_3prog = calculate_bpu_contribution(2_000_000, ("JKK", "JKM", "JHT"), discount_jkk_jkm=False)
        
        # Angka harus sama dengan tes lama (JKK_RATE = 0.01 = 1%)
        self.assertEqual(result_2prog.jkk, 20_000)  # 1% dari 2 juta
        self.assertEqual(result_2prog.jkm, 6_800)  # flat Rp6.800
        self.assertEqual(result_2prog.total, 26_800)  # 20000 + 6800
        
        self.assertEqual(result_3prog.jkk, 20_000)
        self.assertEqual(result_3prog.jkm, 6_800)
        self.assertEqual(result_3prog.jht, 40_000)  # 2% dari 2 juta
        self.assertEqual(result_3prog.total, 66_800)  # 20000 + 6800 + 40000


if __name__ == "__main__":
    unittest.main()
