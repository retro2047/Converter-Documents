"""Convierte un PDF a Word(.docx) conservando el formato)

Opcionalmente aplica ajustes por seccion (margenes, fuente, tamaño y orientacion), 
igual que COFIG_SECCIONES en el script origial.
"""

from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph
from pdf2docx import Converter

from . import ErrorDeConversion

def pdf_a_word(entrada, salida, paginas: list | None = None,
               config_secciones: list | None = None) -> Path:
     """Convierte `entrada` (PDF) en `salida` (DOCX).

    paginas: None para todas, o una lista como [0, 1, 2] (la primera es la 0).
    config_secciones: lista de diccionarios como en el script original, por ejemplo
        [{"seccion": 0, "margen_cm": 2.5, "fuente": "Calibri", "tamano_fuente": 11}]
    """
     entrada, salida = Path(entrada), Path(salida)
     if not entrada.is_file():
          raise ErrorDeConversion(f"No se encontró el archivo: {entrada.name}")
     try:
          convertidor = Converter(str(entrada))
     except Exception as error:
          raise ErrorDeConversion(f"'{entrada.name}' no es un PDF valido.") from error
     try:
          convertidor.convert(str(salida), pages=paginas)
     except Exception as error:
          raise ErrorDeConversion(f"No se pudo convertir '{entrada.name}' a Word.") from error
     finally:
          convertidor.close()
          
     if config_secciones:
          aplicar_configuraciones_por_seccion(salida, config_secciones)
          
     return salida

def listar_secciones(docx_ruta) -> list[dict]:
     """Develve la configuracion de cada del DOCX (para saber que numero usar)"""
     doc = Document(str(docx_ruta))
     secciones = []
     for i, s in enumerate(doc.sections):
          secciones.append({
               "seccion": i,
               "ancho_cm": round(s.page_width.cm, 2),
               "alto_cm": round(s.page_height.cm, 2),
               "orientacion": "horizontal" if s.orientation == WD_ORIENT.LANDSCAPE else "vertical",
               "margenes_cm": [round(m.cm, 2) for m in (s.top_margin, s.bottom_margin, s.left_margin, s.right_margin)],
          })
     return secciones

def _parrafos_por_seccion(doc):
     """Devuelve (indice_de_seccion, parrafos) para cada parrafo del documento"""
     resultado = []
     seccion_actual = 0
     total = len(doc.sections)
     for hijo in doc.element.body.iterchildren():
          if hijo.tag == qn("w:p"):
               resultado.append((seccion_actual, Paragraph(hijo, doc)))
               pPr = hijo.find(qn("w:pPr"))
               if pPr is not None and pPr.find(qn("w:sectPr")) is not None:
                    seccion_actual = min(seccion_actual + 1, total - 1)
     return resultado

def aplicar_configuraciones_por_seccion(docx_ruta, config_secciones: list) -> None:
     """Aplica a cada seccion indica solo lso ajustes que trae su diccionario."""
     doc = Document(str(docx_ruta))
     total = len(doc.sections)
     config_por_indice = {cfg["seccion"]: cfg for cfg in config_secciones}
     
     for idx, cfg in config_por_indice.items():
          if idx >= total:
               raise ErrorDeConversion(f"La seccion {idx} no existe: el documento tiene {total} seccion(es).")
          seccion = doc.sections[idx]
          if cfg.get("margen_cm") is not None:
               margen = Cm(cfg["margen_cm"])
               seccion.top_margin = seccion.bottom_margin = margen
               seccion.left_margin = seccion.right_margin = margen
          if cfg.get("orientacion") is not None:
               ancho, alto = seccion.page_width, seccion.page_height
               if cfg["orientacion"] == "horizontal":
                    seccion.orientation = WD_ORIENT.LANDSCAPE
                    seccion.page_width, seccion.page_height = max(ancho, alto), min(ancho, alto)
               else:
                    seccion.orientation = WD_ORIENT.PORTRAIT
                    seccion.page_width, seccion.page_height = min(ancho, alto), max(ancho, alto)
     con_fuente = {i: c for i, c in config_por_indice.items() if c.get("fuente") or c.get("tamano_fuente")} 
     
     if con_fuente:
          for idx, parrafo in _parrafos_por_seccion(doc):
               cfg = con_fuente.get(idx)
               if not cfg:
                    continue
               for run in parrafo.runs:
                    if cfg.get("fuente"):
                         run.font.name = cfg["fuente"]
                    if cfg.get("tamano_fuente"):
                         run.font.size = Pt(cfg["tamano_fuente"])
                                  
     doc.save(str(docx_ruta))