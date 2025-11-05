"""
Tool 4: Agente de Normatividad y Empoderamiento (RAG simulado)
"""
from __future__ import annotations
from typing import Dict

# Contexto simulado de normativas (RAG lite)
NORMATIVAS = {
    "BPM": "Resolución 2674 de 2013 - Buenas Prácticas de Manufactura.",
    "Saneamiento": "Plan de Saneamiento Básico según Decreto 3075 de 1997.",
    "Etiquetado": "Rotulado conforme a Resolución 5109 de 2005.",
}


def consultar_normativa(pregunta_usuario: str) -> Dict[str, str]:
    p = pregunta_usuario.lower()
    if "bpm" in p:
        base = NORMATIVAS["BPM"]
    elif "saneamiento" in p:
        base = NORMATIVAS["Saneamiento"]
    elif "etiquet" in p:
        base = NORMATIVAS["Etiquetado"]
    else:
        base = (
            "Base normativa principal: Decreto 3075/97, Resolución 2674/13, "
            "Resolución 5109/05. Respuesta generada sin búsqueda externa."
        )
    return {
        "pregunta": pregunta_usuario,
        "respuesta": base,
        "nota": "Este es un RAG simulado con contexto predefinido."
    }


