"""
Orquestador principal basado en Gemini (google-generativeai) con function calling
"""
from __future__ import annotations
import os
from typing import Any, Dict, List, Optional
from dataclasses import dataclass

import google.generativeai as genai  # type: ignore
from dotenv import load_dotenv  # type: ignore

load_dotenv()


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters_schema: Dict[str, Any]
    func: Any


class Orchestrator:
    """Orquesta la conversación y delega a tools usando Gemini function calling."""

    def __init__(self, model_name: str, api_key: Optional[str] = None) -> None:
        api_key = api_key or os.getenv("GOOGLE_API_KEY", "")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY no configurada")
        genai.configure(api_key=api_key)
        self.model_name = model_name
        self.tools: List[ToolSpec] = []
        self.system_instruction = (
            "Eres un orquestador para un bot de Concepto Sanitario en Bogotá. "
            "Detectas la intención del usuario y llamas a la herramienta adecuada. "
            "Siempre responde con empatía, claridad y pasos concretos."
        )
        self._model: Optional[genai.GenerativeModel] = None

    def register_tool(self, tool: ToolSpec) -> None:
        self.tools.append(tool)
        self._model = None  # forzar recreación con nuevas tools

    def _build_model(self) -> genai.GenerativeModel:
        if self._model:
            return self._model
        tools_decl = [
            {
                "function_declarations": [
                    {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.parameters_schema,
                    }
                ]
            }
            for t in self.tools
        ]
        self._model = genai.GenerativeModel(
            model_name=self.model_name,
            system_instruction=self.system_instruction,
            tools=tools_decl if tools_decl else None,
        )
        return self._model

    def process(self, user_text: str) -> str:
        """Procesa el mensaje usando Gemini y ejecuta function calling si aplica."""
        model = self._build_model()
        response = model.generate_content(user_text)

        # Intento de llamadas a herramientas
        if hasattr(response, "candidates") and response.candidates:
            candidate = response.candidates[0]
            function_calls = []
            # API 0.8.x expone llamadas en candidate.function_calls
            if hasattr(candidate, "function_calls") and candidate.function_calls:
                function_calls = candidate.function_calls
            # Ejecutar solo la primera llamada (simple)
            if function_calls:
                fc = function_calls[0]
                name = fc.get("name", "") if isinstance(fc, dict) else getattr(fc, "name", "")
                args = fc.get("args", {}) if isinstance(fc, dict) else getattr(fc, "args", {})
                for t in self.tools:
                    if t.name == name:
                        try:
                            result = t.func(**args)
                            return self._format_tool_result(name, result)
                        except Exception as e:
                            return f"Error al ejecutar {name}: {e}"

        try:
            return response.text.strip()
        except Exception:
            return "No pude procesar tu solicitud, intenta con otra redacción."

    def _format_tool_result(self, name: str, result: Any) -> str:
        if isinstance(result, (dict, list)):
            import json
            return f"Resultado de {name}:\n" + json.dumps(result, ensure_ascii=False, indent=2)
        return f"Resultado de {name}: {result}"


