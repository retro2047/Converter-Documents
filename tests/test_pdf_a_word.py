import pytest
from docx import Document

from conversores import ErrorDeConversion
from conversores.pdf_a_word import listar_secciones, pdf_a_word

def test_convierte_y_converva_texto(pdf_a, tmp_path):
    salida = pdf_a_word(pdf_a, tmp_path / "salida.docx")
    texto = "\n" .join(p.text for p in Document(str(salida)).paragraphs)
    for palabra in ("A1", "A2", "A3"):
        assert palabra in texto


def test_aplica_margen_y_fuente(pdf_a, tmp_path):
    salida = pdf_a_word(pdf_a, tmp_path / "salida.docx", config_secciones=[{"Seccion": 0, "margen_cm": 3.0, "fuente": "Arial"}])
    assert listar_secciones(salida)[0]["margenes_cm"] == [3.0, 3.0, 3.0, 3.0]
    
def test_rechaza_archivo_falso(archivo_falso, tmp_path):
    with pytest.raises(ErrorDeConversion):
        pdf_a_word(archivo_falso, tmp_path / "salida.docx")