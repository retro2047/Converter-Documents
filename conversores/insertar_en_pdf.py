"""Inserta pdf o imagen dentro de otro documento, depsue de la pafina indicada"""

from pathlib import Path
import pymupdf

from . import  ErrorDeConversion

EXIT_IMAGEN = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tiff"}


def _abrir_como_pdf(ruta: Path) -> pymupdf.Document: