import pytest

from conversores import ErrorDeConversion
from conversores.unir_pdf import unir_pdfs
from tests.conftest import textos_de

def test_une_en_orden(pdf_a, pdf_b, tmp_path):
    salida = unir_pdfs([pdf_b, pdf_a], tmp_path / "unido.pdf")
    assert textos_de(salida) == ["B1", "B2", "A1", "A2", "A3"]
    
def test_pide_al_menos_dos(pdf_a, tmp_path):
    with pytest.raises(ErrorDeConversion):
        unir_pdfs([pdf_a], tmp_path / "unido.pdf")
        
def test_rechaza_archivo_falso(pdf_a, archivo_falso, tmp_path):
    with pytest.raises(ErrorDeConversion, match="no es un pdf"):
        unir_pdfs([pdf_a, archivo_falso], tmp_path / "unido.pdf")