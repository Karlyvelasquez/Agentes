"""
Utilidades para generar números de radicado
"""
import random
from datetime import datetime


class GeneradorRadicados:
    """Generador de números de radicado únicos"""
    
    def __init__(self, prefijo: str = "RAD"):
        """
        Inicializa el generador con un prefijo
        
        Args:
            prefijo: Prefijo para los radicados (ej: "RAD", "CON", etc.)
        """
        self.prefijo = prefijo
    
    def generar_numero_radicado(self) -> str:
        """
        Genera un número de radicado único
        
        Formato: PREFIJO-YYYYMMDD-NNNNNN
        
        Returns:
            Número de radicado único
        """
        fecha = datetime.now()
        fecha_str = fecha.strftime("%Y%m%d")
        numero_secuencial = random.randint(100000, 999999)
        
        return f"{self.prefijo}-{fecha_str}-{numero_secuencial}"
    
    def validar_radicado(self, numero_radicado: str) -> bool:
        """
        Valida el formato de un número de radicado
        
        Args:
            numero_radicado: Número de radicado a validar
            
        Returns:
            True si el formato es válido, False en caso contrario
        """
        try:
            partes = numero_radicado.split("-")
            if len(partes) != 3:
                return False
            if partes[0] != self.prefijo:
                return False
            if len(partes[1]) != 8 or not partes[1].isdigit():
                return False
            if len(partes[2]) != 6 or not partes[2].isdigit():
                return False
            return True
        except:
            return False

