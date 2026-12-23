"""Inserta PDF o imágenes dentro de otro PDF, después de la página indicada
(antes: Unirpdfword.py)."""

from pathlib import Path

import pymupdf  # el mismo PyMuPDF que antes importabas como "fitz"

from . import ErrorDeConversion

EXT_IMAGEN = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tif", ".tiff"}


def _abrir_como_pdf(ruta: Path) -> pymupdf.Document:
    """Abre un PDF, o convierte una imagen en un PDF de una página."""
    if not ruta.is_file():
        raise ErrorDeConversion(f"No se encontró el archivo: {ruta.name}")
    extension = ruta.suffix.lower()
    if extension != ".pdf" and extension not in EXT_IMAGEN:
        raise ErrorDeConversion(f"Formato no soportado: {ruta.name}")
    try:
        doc = pymupdf.open(ruta)
        if doc.is_pdf:
            return doc
        pdf_bytes = doc.convert_to_pdf()
        doc.close()
        return pymupdf.open("pdf", pdf_bytes)
    except ErrorDeConversion:
        raise
    except Exception as error:
        raise ErrorDeConversion(f"No se pudo leer '{ruta.name}'.") from error


def insertar_en_pdf(pdf_principal, insertos: list, salida) -> Path:
    """Inserta archivos dentro de `pdf_principal` y guarda el resultado en `salida`.

    insertos: lista de diccionarios, por ejemplo
        [{"rutas": ["cronograma.pdf"], "pagina_despues_de": 14},
         {"rutas": ["planta1.pdf", "foto.jpg"], "pagina_despues_de": 119}]
    pagina_despues_de usa el número de página como lo ves (0 = al inicio).
    """
    pdf_principal, salida = Path(pdf_principal), Path(salida)
    if pdf_principal.suffix.lower() != ".pdf":
        raise ErrorDeConversion("El documento principal debe ser un PDF.")
    principal = _abrir_como_pdf(pdf_principal)

    try:
        total = principal.page_count
        for item in insertos:
            pagina = item["pagina_despues_de"]
            if not 0 <= pagina <= total:
                raise ErrorDeConversion(
                    f"La página {pagina} no existe: el documento tiene {total} páginas.")

        # De mayor a menor página: así los números siguen siendo válidos.
        for item in sorted(insertos, key=lambda x: x["pagina_despues_de"], reverse=True):
            rutas = item["rutas"] if isinstance(item["rutas"], list) else [item["rutas"]]
            bloque = pymupdf.open()
            try:
                for ruta in rutas:
                    parte = _abrir_como_pdf(Path(ruta))
                    bloque.insert_pdf(parte)
                    parte.close()
                principal.insert_pdf(bloque, start_at=item["pagina_despues_de"])
            finally:
                bloque.close()

        principal.save(salida)
    finally:
        principal.close()

    return salida