#!/usr/bin/env python3
"""Test L-20b: nominal ambigu tidak disimpan sebagai penghasilan di riwayat"""
import sys
sys.path.insert(0, '.')

import unittest
from sapa.conversation_context import build_conversation_context


class TestL20bAmbiguousNominalFix(unittest.TestCase):
    def test_a_nominal_ambigu_tidak_diwarisi(self):
        """Riwayat ['Penghasilan 1 juta 500'] + 'Hitung iuran' -> base_income None"""
        history = [
            {"role": "user", "content": "Penghasilan 1 juta 500"},
        ]
        
        question = "Hitung iuran"
        ctx = build_conversation_context(question, history)
        
        # HARAPAN: base_income None karena nominal ambigu tidak boleh disimpan
        self.assertIsNone(ctx.base_income, 
            "Nominal ambigu '1 juta 500' tidak boleh disimpan sebagai penghasilan di riwayat")
    
    def test_b_nominal_jelas_tetap_diwarisi(self):
        """Riwayat ['Penghasilan 1 juta 500 ribu'] + 'Hitung iuran' -> base_income 1.500.000"""
        history = [
            {"role": "user", "content": "Penghasilan 1 juta 500 ribu"},
        ]
        
        question = "Hitung iuran"
        ctx = build_conversation_context(question, history)
        
        # HARAPAN: base_income 1.500.000 karena nominal jelas
        self.assertEqual(ctx.base_income, 1_500_000,
            "Nominal jelas '1 juta 500 ribu' tetap boleh disimpan sebagai penghasilan di riwayat")
    
    def test_c_nominal_ambigu_lalu_jelas_tetap_diwarisi(self):
        """Riwayat ['Penghasilan 1 juta 500', 'Maksud saya 1,5 juta'] + 'Hitung iuran' -> base_income 1.500.000"""
        history = [
            {"role": "user", "content": "Penghasilan 1 juta 500"},
            {"role": "assistant", "content": "Mohon klarifikasi..."},
            {"role": "user", "content": "Maksud saya 1,5 juta"},
        ]
        
        question = "Hitung iuran"
        ctx = build_conversation_context(question, history)
        
        # HARAPAN: base_income 1.500.000 dari pesan terakhir yang jelas
        self.assertEqual(ctx.base_income, 1_500_000,
            "Setelah klarifikasi, nominal jelas '1,5 juta' harus diwarisi")
    
    def test_d_tes_lama_tetap_lulus(self):
        """Tes lama: riwayat nominal jelas tetap lulus"""
        history = [
            {"role": "user", "content": "Penghasilan saya 2 juta."},
            {"role": "user", "content": "Sekarang pakai penghasilan 3 juta."},
        ]
        
        question = "Hitung iuran untuk JKK"
        ctx = build_conversation_context(question, history)
        
        # HARAPAN: base_income 3.000.000 (nominal jelas, tidak ambigu)
        self.assertEqual(ctx.base_income, 3_000_000,
            "Nominal jelas '3 juta' harus diwarisi")
        self.assertEqual(ctx.programs, ("JKK",),
            "Program JKK dari pertanyaan saat ini")


if __name__ == "__main__":
    unittest.main()
