"""
Tool 2: Agente de Autoregulación y Seguimiento
"""
from __future__ import annotations
from typing import Dict, List

PENDIENTES_FAKE = {
    "COM123": [
        "Actualizar plan de saneamiento básico",
        "Señalizar áreas de manipulación de alimentos",
        "Capacitación en BPM para operarios nuevos",
    ],
    "COM456": [
        "Reparar lavamanos del área de empaque",
    ],
}


def recordar_pendientes(id_comercio: str) -> Dict[str, List[str]]:
    pendientes = PENDIENTES_FAKE.get(id_comercio.upper(), [])
    return {
        "id_comercio": id_comercio,
        "pendientes": pendientes,
        "mensaje": "Sin registros" if not pendientes else "Pendientes encontrados"
    }


