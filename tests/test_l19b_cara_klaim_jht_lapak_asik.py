"""
Tests untuk L-19b: Jawaban tetap untuk "cara klaim JHT lewat Lapak Asik"

Tujuan: pertanyaan presis tentang cara klaim JHT lewat Lapak Asik dijawab dengan 
teks tetap (bukan LLM).
"""

import pytest
from sapa.chatbot import _prepare_ask, CARA_KLAIM_JHT_LAPAK_ASIK_ANSWER


class FakeRetriever:
    """Retriever palsu untuk testing tanpa vector store."""
    def similarity_search_with_score(self, query, k=8):
        return []
    
    def invoke(self, query):
        """Fallback untuk retriever tanpa scoring."""
        return []


def test_exact_triggers_return_static_answer():
    """L-19b(a): Semua variasi pemicu menghasilkan static_answer dengan marker khas."""
    retriever = FakeRetriever()
    
    exact_questions = [
        "cara klaim jht lewat lapak asik",
        "cara klaim jht di lapak asik",
        "cara klaim jht via lapak asik",
        "klaim jht lewat lapak asik",
        "langkah klaim jht lewat lapak asik",
        "bagaimana cara klaim jht lewat lapak asik",
        "cara pakai lapak asik",
        "cara klaim lewat lapak asik",
        # Dengan huruf besar & tanda baca
        "Cara Klaim JHT lewat Lapak Asik?",
        "Bagaimana Cara Klaim JHT via Lapak Asik!",
        "CARA PAKAI LAPAK ASIK",
    ]
    
    for q in exact_questions:
        plan = _prepare_ask(q, retriever, history=None)
        assert plan.static_answer is not None, f"Harus ada static_answer untuk: {q}"
        assert "e-survey" in plan.static_answer, f"Harus ada 'e-survey' di jawaban untuk: {q}"


def test_non_triggers_do_not_return_static_answer():
    """L-19b(b): Pertanyaan penjelasan atau gabungan TIDAK memicu jawaban tetap ini."""
    retriever = FakeRetriever()
    
    non_trigger_questions = [
        "Apa itu Lapak Asik?",  # Harus RAG (penjelasan)
        "Cara klaim JHT lewat JMO",  # Harus L-16 (JMO)
        "Cara klaim JHT",  # Harus L-18 (Umum)
        "Cara daftar BPU?",  # Harus L-13 (BPU)
        "Dokumen klaim JHT lewat Lapak Asik kalau resign",  # Terlalu spesifik
        "Berapa lama klaim JHT di Lapak Asik?",  # Pertanyaan waktu/durasi
    ]
    
    for q in non_trigger_questions:
        plan = _prepare_ask(q, retriever, history=None)
        # Jika ada static_answer, tidak boleh jawaban Lapak Asik (tidak boleh ada marker e-survey)
        if plan.static_answer:
            assert "e-survey" not in plan.static_answer, (
                f"Tidak boleh trigger jawaban Lapak Asik L-19b untuk: {q}"
            )


def test_l16_jmo_still_works():
    """L-19b(c): Jawaban L-16 (JMO) tetap bekerja dan tidak dibajak oleh L-19b."""
    retriever = FakeRetriever()
    
    plan = _prepare_ask("Cara klaim JHT lewat JMO", retriever, history=None)
    assert plan.static_answer is not None
    assert "3 centang hijau" in plan.static_answer
    assert "e-survey" not in plan.static_answer


def test_l18_jht_umum_still_works():
    """L-19b(d): Jawaban L-18 (JHT umum) tetap bekerja dan tidak dibajak oleh L-19b."""
    retriever = FakeRetriever()
    
    plan = _prepare_ask("Cara klaim JHT", retriever, history=None)
    assert plan.static_answer is not None
    assert "tiga cara" in plan.static_answer.lower()
    assert "e-survey" not in plan.static_answer


def test_static_answer_content_complete():
    """L-19b(e): Jawaban tetap lengkap mencakup portal, pilihan layanan, dan 8 langkah."""
    retriever = FakeRetriever()
    
    plan = _prepare_ask("cara klaim jht lewat lapak asik", retriever, history=None)
    assert plan.static_answer is not None
    
    # Harus ada judul
    assert "### Cara Klaim JHT lewat Lapak Asik" in plan.static_answer
    
    # Harus ada URL portal
    assert "https://lapakasik.bpjsketenagakerjaan.go.id" in plan.static_answer
    
    # Harus ada pilihan layanan Online & Onsite
    assert "Lapak Asik Online" in plan.static_answer
    assert "Lapak Asik Onsite" in plan.static_answer
    
    # Harus ada 8 langkah
    assert "1. Pastikan sebab klaim" in plan.static_answer
    assert "8. Isi e-survey kepuasan layanan" in plan.static_answer
