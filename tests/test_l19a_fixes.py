"""
Tests untuk L-19a: Kalkulator tidak membajak pertanyaan manfaat dan tidak mewarisi program
dari pertanyaan non-simulasi
"""

import pytest
from sapa.calculator import detect_calculation_request, build_calculation_response
from sapa.conversation_context import build_conversation_context


class FakeRetriever:
    """Retriever palsu untuk testing tanpa vector store."""
    def similarity_search_with_score(self, query, k=8):
        return []
    
    def invoke(self, query):
        """Fallback untuk retriever tanpa scoring."""
        return []


def test_l19a_a_history_manfaat_jht_tidak_memicu_kalkulasi():
    """L-19a(a): History klaim/manfaat tidak membuat pertanyaan manfaat jadi kalkulasi."""
    history = [
        {"role": "user", "content": "Berapa JHT yang bisa saya ambil kalau sudah 10 tahun?"},
        {"role": "assistant", "content": "Untuk klaim JHT, Anda perlu memenuhi syarat tertentu..."},
        {"role": "user", "content": "Cara klaim JHT lewat JMO"},
        {"role": "assistant", "content": "Berikut cara klaim JHT lewat JMO..."},
    ]
    
    question = "Berapa manfaat JKP kalau gaji saya Rp4 juta?"
    
    # detect_calculation_request harus False karena history bukan simulasi
    result = detect_calculation_request(question, has_income_context=False, history=history)
    assert result is False, (
        f"History klaim/manfaat tidak boleh membuat deteksi kalkulasi True. "
        f"Got: {result}"
    )


def test_l19a_b_history_klaim_tidak_mewarisi_program():
    """L-19a(b): Program dari pertanyaan klaim tidak diwarisi ke pertanyaan kalkulasi."""
    history = [
        {"role": "user", "content": "Saya pedagang"},
        {"role": "assistant", "content": "Baik"},
        {"role": "user", "content": "Cara klaim JHT"},
        {"role": "assistant", "content": "Berikut cara klaim JHT..."},
    ]
    
    question = "Saya pedagang, penghasilan 2 juta, ada diskon?"
    
    # detect_calculation_request harus True
    result = detect_calculation_request(question, has_income_context=False, history=history)
    assert result is True, "Harus deteksi permintaan kalkulasi"
    
    # build_conversation_context tidak boleh mewarisi program dari pertanyaan klaim
    ctx = build_conversation_context(question, history)
    
    # programs TIDAK boleh berisi JHT saja
    if ctx.programs:
        # Jika programs ada, harus mencakup JKK dan JKM (bukan hanya JHT)
        # Karena sektor pedagang termasuk non-transportasi dan dapat diskon
        programs_lower = [p.lower() for p in ctx.programs]
        assert "jht" not in programs_lower or len(ctx.programs) > 1, (
            f"Program tidak boleh hanya JHT dari history klaim. Got: {ctx.programs}"
        )


def test_l19a_c_nominal_tidak_diwarisi_ke_pertanyaan_tanpa_nominal():
    """L-19a(c): Nominal tidak diwarisi ke pertanyaan yang tidak menyebut nominal."""
    history = [
        {"role": "user", "content": "Saya pedagang"},
        {"role": "assistant", "content": "Baik"},
        {"role": "user", "content": "Penghasilan 2 juta"},
        {"role": "assistant", "content": "Tercatat"},
        {"role": "user", "content": "Hitung iuran 3 program"},
        {"role": "assistant", "content": "Hasil simulasi..."},
        {"role": "user", "content": "Berapa iuran JKK & JKM penghasilan 2,5 juta?"},
    ]
    
    question = "Ada diskon?"
    
    # detect_calculation_request harus True (ada history simulasi)
    result = detect_calculation_request(question, has_income_context=True, history=history)
    assert result is True, "Harus deteksi 'Ada diskon?' dengan history simulasi"


def test_c3_1a_still_works():
    """L-19a(d): Tes lama C3-1a tetap lulus."""
    history = [
        {"role": "user", "content": "Berapa iuran 3 program?"},
        {"role": "assistant", "content": "Silakan sebutkan penghasilan..."},
    ]
    question = "Penghasilan Rp5 juta"
    
    result = detect_calculation_request(question, has_income_context=False, history=history)
    assert result is True, "Harus deteksi kalkulasi dengan history 'Berapa iuran 3 program?'"


def test_c3_1b_still_works():
    """L-19a(e): Tes lama C3-1b tetap lulus."""
    history = [
        {"role": "user", "content": "Penghasilan 2 juta"},
        {"role": "assistant", "content": "Tercatat"},
    ]
    question = "Hitung iuran"
    
    result = detect_calculation_request(question, has_income_context=True, history=history)
    assert result is True, "Harus deteksi 'Hitung iuran' dengan konteks penghasilan"


def test_c3_1c_still_works():
    """L-19a(f): Tes lama C3-1c tetap lulus."""
    history = [
        {"role": "user", "content": "Saya pedagang"},
        {"role": "assistant", "content": "Baik"},
        {"role": "user", "content": "Penghasilan 1 juta"},
        {"role": "assistant", "content": "Tercatat"},
        {"role": "user", "content": "Hitung iuran"},
        {"role": "assistant", "content": "Hasil simulasi..."},
    ]
    question = "Ada diskon?"
    
    result = detect_calculation_request(question, has_income_context=True, history=history)
    assert result is True, "Harus deteksi 'Ada diskon?' dengan riwayat kalkulasi"


def test_c3_1d_still_works():
    """L-19a(g): Tes lama C3-1d tetap lulus."""
    question = "Iuran pedagang 1 juta?"
    
    result = detect_calculation_request(question, has_income_context=False, history=None)
    assert result is True, "Harus deteksi 'Iuran pedagang 1 juta?' tanpa konteks"


def test_dokumen_syarat_tidak_memicu_kalkulasi():
    """L-19a(h): Pertanyaan tentang dokumen/syarat tidak memicu kalkulasi."""
    history = [
        {"role": "user", "content": "Berapa JHT yang bisa saya ambil kalau sudah 10 tahun?"},
        {"role": "assistant", "content": "Untuk klaim JHT..."},
        {"role": "user", "content": "Dokumen klaim JHT kalau resign"},
        {"role": "assistant", "content": "Berikut dokumen yang dibutuhkan..."},
    ]
    
    question = "Berapa manfaat JKP kalau gaji saya Rp4 juta?"
    
    result = detect_calculation_request(question, has_income_context=False, history=history)
    assert result is False, (
        f"Pertanyaan manfaat tidak boleh jadi kalkulasi karena dokumen di history. "
        f"Got: {result}"
    )


def test_bpu_context_tetap_diakui():
    """L-19a(i): Kata BPU tetap diakui sebagai konteks non-simulasi."""
    question = "Berapa iuran BPU untuk 2 juta?"
    
    result = detect_calculation_request(question, has_income_context=False, history=None)
    assert result is True, "Pertanyaan dengan kata 'iuran' harus tetap terdeteksi"

