"""Datos de prueba: Crear PDF e imagenes pequeños en una carpeta temporal

tmp_path es una carpeta tenporal que pytest cre y luego se borra solo; funciuona em ambos SO
"""

import pymupdf
import pytest

def crear_pdf(ruta, textos):
    """Crea un PDF con una pagina por cada texto de la lista."""
    doc = pymupdf.open()
    for texto in textos:
        pagina = doc.new_page()
        pagina.insert_text((72, 72), texto, fontsize=14)
    doc.save(ruta)
    doc.close()
    return ruta

@pytest.fixture
def pdf_a(tmp_path):
    return crear_pdf(tmp_path / "a.pdf", ["A1", "A2", "A3"])

@pytest.fixture
def pdf_b(tmp_path):
    return crear_pdf(tmp_path / "b.pdf", ["B1", "B2"])

@pytest.fixture
def imagen_png(tmp_path):
    ruta = tmp_path / "foto.png"
    pixmap = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 40, 20), False)
    pixmap.clear_with(200)
    pixmap.save(ruta)
    return ruta

@pytest.fixture
def archivo_falso(tmp_path):
    ruta = tmp_path / "falso.pdf"
    ruta.write_text("esto no es un pdf", encoding="utf-8")
    return ruta

def textos_de(ruta):
    """Devuelve el texto si espacios sobrantes"""
    with pymupdf.open(ruta) as doc:
        return [pagina.get_text().strip() for pagina in doc]