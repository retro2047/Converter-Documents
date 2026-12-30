import pytest

from conversores import ErrorDeConversion
from conversores.insertar_en_pdf import insertar_en_pdf
from tests.conftest import textos_de


def test_inserta_despues_de_pagina(pdf_a, pdf_b, tmp_path):
    salida = insertar_en_pdf(pdf_a, [{"rutas": [pdf_b], "pagina_despues_de": 1}],
                             tmp_path / "salida.pdf")
    assert textos_de(salida) == ["A1", "B1", "B2", "A2", "A3"]


def test_varios_insertos_e_imagen(pdf_a, pdf_b, imagen_png, tmp_path):
    insertos = [
        {"rutas": [pdf_b], "pagina_despues_de": 0},
        {"rutas": [imagen_png], "pagina_despues_de": 3},
    ]
    salida = insertar_en_pdf(pdf_a, insertos, tmp_path / "salida.pdf")
    # B al inicio, la imagen (página sin texto) al final
    assert textos_de(salida) == ["B1", "B2", "A1", "A2", "A3", ""]


def test_pagina_fuera_de_rango(pdf_a, pdf_b, tmp_path):
    with pytest.raises(ErrorDeConversion, match="no existe"):
        insertar_en_pdf(pdf_a, [{"rutas": [pdf_b], "pagina_despues_de": 99}],
                        tmp_path / "salida.pdf")


def test_principal_debe_ser_pdf(imagen_png, pdf_b, tmp_path):
    with pytest.raises(ErrorDeConversion, match="debe ser un PDF"):
        insertar_en_pdf(imagen_png, [{"rutas": [pdf_b], "pagina_despues_de": 0}],
                        tmp_path / "salida.pdf")