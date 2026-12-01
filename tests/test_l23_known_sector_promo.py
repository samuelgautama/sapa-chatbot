#!/usr/bin/env python3
"""Test L-23: ingatkan promo saat sektor sudah diketahui tetapi diskon belum diminta"""
import sys
sys.path.insert(0, '.')

import unittest
from datetime import date
from unittest.mock import patch
from sapa.conversation_context import ConversationContext
from sapa.chatbot import _try_deterministic_calculation
from sapa.calculator import promo_status


class TestL23KnownSectorPromoNote(unittest.TestCase):
    def test_a_riwayat_dengan_sektor_transportasi_catatan_promo_muncul(self):
        """Riwayat dengan sektor transportasi -> catatan promo muncul 1 kali, harga tetap penuh"""
        context = ConversationContext(base_income=1_500_000, sector="transportasi", inherited_slots=["sector"])
        
        with patch('sapa.chatbot.today_jakarta', return_value=date(2026, 12, 1)), \
             patch('sapa.calculator.today_jakarta', return_value=date(2026, 12, 1)):
            response = _try_deterministic_calculation("Hitung iuran", context)
        
        self.assertIn("Promo 50% untuk JKK dan JKM sedang berlaku untuk sektor transportasi", response,
            "Catatan promo sektor transportasi harus muncul")
        self.assertEqual(response.count("Harga di atas belum memakai diskon"), 1,
            "Catatan promo harus muncul tepat 1 kali")
        self.assertNotIn("setelah diskon 50%", response,
            "Harga harus tetap penuh tanpa diskon")
    
    def test_b_riwayat_dengan_sektor_non_transportasi_catatan_promo_muncul(self):
        """Riwayat dengan sektor non-transportasi -> catatan promo muncul 1 kali"""
        context = ConversationContext(base_income=2_000_000, sector="non_transportasi", inherited_slots=["sector"])
        
        with patch('sapa.chatbot.today_jakarta', return_value=date(2026, 12, 1)), \
             patch('sapa.calculator.today_jakarta', return_value=date(2026, 12, 1)):
            response = _try_deterministic_calculation("Hitung iuran", context)
        
        self.assertIn("Promo 50% untuk JKK dan JKM sedang berlaku untuk sektor non-transportasi", response,
            "Catatan promo sektor non-transportasi harus muncul")
        self.assertEqual(response.count("Harga di atas belum memakai diskon"), 1,
            "Catatan promo harus muncul tepat 1 kali")
    
    def test_c_promo_tidak_aktif_tidak_ada_catatan(self):
        """Pada tanggal di luar periode promo -> tidak ada catatan"""
        context = ConversationContext(base_income=2_000_000, sector="non_transportasi", inherited_slots=["sector"])
        
        with patch('sapa.chatbot.today_jakarta', return_value=date(2027, 1, 2)), \
             patch('sapa.calculator.today_jakarta', return_value=date(2027, 1, 2)):
            _, eligible = promo_status(sector="non_transportasi", on_date=date(2027, 1, 2))
            self.assertFalse(eligible, "Promo harus tidak aktif pada 2027-01-02")
            response = _try_deterministic_calculation("Hitung iuran", context)
        
        self.assertNotIn("Harga di atas belum memakai diskon", response,
            "Tidak boleh ada catatan promo bila promo tidak aktif")
    
    def test_d_diskon_diterapkan_tidak_ada_catatan_harga_penuh(self):
        """Diskon diterapkan -> tidak ada catatan harga penuh"""
        context = ConversationContext(base_income=3_000_000, programs=("JKK", "JKM"), sector="transportasi")
        
        with patch('sapa.chatbot.today_jakarta', return_value=date(2026, 12, 1)), \
             patch('sapa.calculator.today_jakarta', return_value=date(2026, 12, 1)):
            response = _try_deterministic_calculation("Berapa iuran JKK JKM pengemudi ojek ada diskon?", context)
        
        self.assertIn("setelah diskon 50%", response,
            "Diskon harus diterapkan")
        self.assertNotIn("Harga di atas belum memakai diskon", response,
            "Tidak boleh ada catatan harga penuh bila diskon sudah diterapkan")
    
    def test_e_sektor_tidak_diketahui_perilaku_l21b_tidak_berubah(self):
        """Sektor tidak diketahui -> perilaku L-21b tidak berubah (catatan lama)"""
        context = ConversationContext(base_income=2_000_000)
        
        with patch('sapa.chatbot.today_jakarta', return_value=date(2026, 12, 1)), \
             patch('sapa.calculator.today_jakarta', return_value=date(2026, 12, 1)):
            response = _try_deterministic_calculation("Hitung iuran", context)
        
        self.assertIn("sebutkan sektor (transportasi atau non-transportasi)", response,
            "Catatan L-21b harus muncul untuk sektor tidak diketahui")
        self.assertNotIn("sedang berlaku untuk sektor", response,
            "Catatan L-23 (sektor diketahui) tidak boleh muncul untuk sektor tidak diketahui")
    
    def test_f_jawaban_dua_opsi_catatan_sekali(self):
        """Jawaban dua opsi dengan sektor diketahui -> catatan promo muncul sekali"""
        context = ConversationContext(base_income=2_000_000, sector="transportasi", inherited_slots=["sector"])
        
        with patch('sapa.chatbot.today_jakarta', return_value=date(2026, 12, 1)), \
             patch('sapa.calculator.today_jakarta', return_value=date(2026, 12, 1)):
            response = _try_deterministic_calculation("Hitung iuran", context)
        
        self.assertEqual(response.count("Harga di atas belum memakai diskon"), 1,
            "Catatan promo harus muncul tepat 1 kali pada jawaban dua opsi")
        self.assertIn("sedang berlaku untuk sektor transportasi", response,
            "Catatan harus menyebutkan sektor transportasi")


if __name__ == "__main__":
    unittest.main()