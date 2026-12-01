#!/usr/bin/env python3
"""Test L-22: kenali ojek, angkot, dan sopir sebagai sektor transportasi"""
import sys
sys.path.insert(0, '.')

import unittest
from datetime import date
from sapa.calculator import detect_sector, calculate_bpu_contribution, promo_status
from sapa.conversation_context import build_conversation_context
from sapa.chatbot import _try_deterministic_calculation


class TestL22TransportKeywords(unittest.TestCase):
    def test_a_pengemudi_ojek_adalah_transportasi(self):
        """'pengemudi ojek' harus dikenali sebagai sektor transportasi"""
        sector = detect_sector("pengemudi ojek penghasilan 3 juta ada diskon?")
        self.assertEqual(sector, "transportasi",
            "Kata 'ojek' harus dikenali sebagai transportasi")
        
        # Validasi promo transportasi aktif
        status, eligible = promo_status(sector=sector, on_date=date(2026, 12, 1))
        self.assertTrue(eligible, "Promo transportasi harus aktif pada 2026-12-01")
        self.assertIn("transportasi", status.lower())
    
    def test_b_sopir_angkot_adalah_transportasi(self):
        """'sopir angkot' harus dikenali sebagai sektor transportasi"""
        sector = detect_sector("sopir angkot penghasilan 2 juta ada diskon?")
        self.assertEqual(sector, "transportasi",
            "'sopir' dan 'angkot' harus dikenali sebagai transportasi")
        
        status, eligible = promo_status(sector=sector, on_date=date(2026, 12, 1))
        self.assertTrue(eligible)
    
    def test_c_pedagang_tetap_non_transportasi(self):
        """'pedagang' tetap dikenali sebagai non-transportasi"""
        sector = detect_sector("Saya pedagang, penghasilan 2 juta, ada diskon?")
        self.assertEqual(sector, "non_transportasi",
            "Pedagang harus tetap dikenali sebagai non-transportasi")
        
        status, eligible = promo_status(sector=sector, on_date=date(2026, 12, 1))
        self.assertTrue(eligible, "Promo non-transportasi harus aktif pada 2026-12-01")
        self.assertIn("non-transportasi", status)
    
    def test_d_ojek_standalone_adalah_transportasi(self):
        """'ojek' (tanpa 'online') harus dikenali sebagai transportasi"""
        sector = detect_sector("ojek penghasilan 1 juta")
        self.assertEqual(sector, "transportasi",
            "'ojek' standalone harus dikenali sebagai transportasi")
    
    def test_e_grab_gojek_adalah_transportasi(self):
        """'grab' dan 'gojek' harus dikenali sebagai transportasi"""
        sector_grab = detect_sector("pengemudi grab penghasilan 2 juta")
        self.assertEqual(sector_grab, "transportasi",
            "'grab' harus dikenali sebagai transportasi")
        
        sector_gojek = detect_sector("driver gojek penghasilan 2 juta")
        self.assertEqual(sector_gojek, "transportasi",
            "'gojek' harus dikenali sebagai transportasi")
    
    def test_f_taksi_online_adalah_transportasi(self):
        """'taksi online' harus dikenali sebagai transportasi"""
        sector = detect_sector("sopir taksi online penghasilan 3 juta")
        self.assertEqual(sector, "transportasi",
            "'taksi online' harus dikenali sebagai transportasi")
    
    def test_g_transportasi_menang_bila_ambigu(self):
        """Bila ada kata transportasi dan non-transportasi, transportasi menang (dicek lebih dulu)"""
        # Pesan ambigu: memuat kata dari kedua sektor
        sector = detect_sector("pedagang ojek penghasilan 2 juta")
        self.assertEqual(sector, "transportasi",
            "Transportasi harus menang bila ada kata dari kedua sektor (transportasi dicek lebih dulu)")
    
    def test_h_e2e_pengemudi_ojek_dengan_diskon(self):
        """End-to-end: 'pengemudi ojek penghasilan 3 juta ada diskon?' harus dapat diskon 50%"""
        # Gunakan _try_deterministic_calculation dengan ConversationContext yang sudah memiliki base_income dan programs
        from sapa.conversation_context import ConversationContext
        context = ConversationContext(base_income=3_000_000, programs=("JKK", "JKM"), sector="transportasi")
        question = "Berapa iuran JKK JKM pengemudi ojek ada diskon?"
        response = _try_deterministic_calculation(question, context)
        
        # Pastikan sektor transportasi dikenali
        self.assertIn("transportasi", response.lower(),
            "Response harus menyebutkan sektor transportasi")
        
        # Pastikan diskon diterapkan
        self.assertIn("setelah diskon 50%", response,
            "Response harus menunjukkan diskon 50% diterapkan")
        
        # Validasi angka: JKK 3 juta dengan diskon 50% -> 1% * 3jt * 50% = 15.000
        result = calculate_bpu_contribution(3_000_000, ("JKK", "JKM"), discount_jkk_jkm=True)
        self.assertEqual(result.jkk, 15_000, "JKK dengan diskon 50% harus 15.000")
        self.assertEqual(result.jkm, 3_400, "JKM dengan diskon 50% harus 3.400")


if __name__ == "__main__":
    unittest.main()

