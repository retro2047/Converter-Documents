"""Une varios PDF en uno solo, en el orden recibido (antes: pdfsdefinitvo.py)."""

from pathlib import Path

from pypdf import PdfWriter
from pypdf.errors import PdfReadError

from . import ErrorDeConversion


def unir_pdfs(entradas: list, salida) -> Path:
    """Une los PDF de `entradas` (en ese orden) y guarda el resultado en `salida`."""
    entradas = [Path(ruta) for ruta in entradas]
    salida = Path(salida)

    if len(entradas) < 2:
        raise ErrorDeConversion("Sube al menos dos PDF para unir.")

    writer = PdfWriter()
    try:
        for ruta in entradas:
            if not ruta.is_file():
                raise ErrorDeConversion(f"No se encontró el archivo: {ruta.name}")
            try:
                writer.append(ruta)
            except (PdfReadError, ValueError) as error:
                raise ErrorDeConversion(f"'{ruta.name}' no es un PDF válido.") from error
        writer.write(salida)
    finally:
        writer.close()

    return salida