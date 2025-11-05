"""
Tool 3: Agente Informativo (Primer Contacto)
"""
from __future__ import annotations
from typing import Dict, List


def explicar_tramite() -> str:
    return (
        "El Concepto Sanitario es una evaluación de las condiciones higiénico-"
        "sanitarias de un establecimiento. Permite verificar el cumplimiento de "
        "la normatividad vigente y orientar acciones correctivas."
    )


REQUISITOS_POR_TIPO = {
    "restaurante": [
        "Plan de Saneamiento Básico",
        "Capacitación en BPM",
        "Control de plagas",
        "Lavamanos dotados y funcionando",
    ],
    "tienda": [
        "Áreas limpias y señalizadas",
        "Manejo adecuado de residuos",
    ],
}


def listar_requisitos(tipo_comercio: str) -> Dict[str, List[str]]:
    req = REQUISITOS_POR_TIPO.get(tipo_comercio.lower(), [
        "Plan de Saneamiento Básico",
        "Capacitación en BPM",
    ])
    return {"tipo_comercio": tipo_comercio, "requisitos": req}


