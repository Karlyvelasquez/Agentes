"""
Tool 1: Agente de Trazabilidad y Radicados
"""
from __future__ import annotations
from datetime import datetime
from typing import Dict

from utils.generador_radicados import GeneradorRadicados

generador = GeneradorRadicados(prefijo="CON")


def generar_radicado(datos_ciudadano: Dict[str, str]) -> Dict[str, str]:
    numero = generador.generar_numero_radicado()
    return {
        "id_radicado": numero,
        "fecha": datetime.now().isoformat(),
        "solicitante": datos_ciudadano.get("nombre", "No especificado"),
        "estado": "Recibido",
        "mensaje": f"Se creó el radicado {numero}"
    }


def consultar_estado_radicado(id_radicado: str) -> Dict[str, str]:
    estados = ["Recibido", "En revisión", "En visita", "Concepto emitido"]
    indice = sum(ord(c) for c in id_radicado) % len(estados)
    return {
        "id_radicado": id_radicado,
        "estado": estados[indice],
        "ultima_actualizacion": datetime.now().isoformat()
    }


