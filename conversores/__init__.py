"""Funciones para convertir documentos

Cada funcion recibe una ruta de entrada y una ruta de salida, y devuelve la ruta del 
archivo generado. si algo sale mal, lanza ErrorDeConversion con un mensaje que se le 
puede mosrtar al usuario
"""

class ErrorDeConversion(Exception):
    """Error con un mensaje claro para el usuario final"""