"""
Agente con ADK de Google para generar radicados de solicitudes de concepto ciudadano
"""
import os
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv  # type: ignore

try:
    from google.adk.agents import LlmAgent  # type: ignore
    from google.adk.tools import google_search, FunctionTool  # type: ignore
except ImportError:
    print("ADK de Google no está instalado. Instala con: pip install google-adk")
    raise

from models.solicitud import ConceptoCiudadano, Radicado
from utils.generador_radicados import GeneradorRadicados

# Cargar variables de entorno
load_dotenv()

# Inicializar generador de radicados
generador = GeneradorRadicados(prefijo="CON")


def crear_radicado(solicitud_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Crea un radicado para una solicitud de concepto ciudadano.
    
    Requiere: tipo_solicitud, nombre_solicitante, documento_identidad, correo_electronico, descripcion.
    Opcional: telefono.
    
    Args:
        solicitud_data: Diccionario con los datos de la solicitud
        
    Returns:
        Diccionario con el radicado creado
    """
    try:
        # Crear objeto de solicitud
        solicitud = ConceptoCiudadano(**solicitud_data)
        
        # Generar número de radicado
        numero_radicado = generador.generar_numero_radicado()
        
        # Crear radicado
        radicado = Radicado(
            numero_radicado=numero_radicado,
            solicitud=solicitud
        )
        
        return {
            "success": True,
            "radicado": radicado.to_dict(),
            "mensaje": f"Radicado {numero_radicado} creado exitosamente"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "mensaje": "Error al crear el radicado"
        }


def validar_datos_solicitud(solicitud_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Valida que todos los datos requeridos para una solicitud estén presentes y completos.
    
    Args:
        solicitud_data: Diccionario con los datos de la solicitud
        
    Returns:
        Diccionario con resultado de la validación
    """
    campos_requeridos = [
        "tipo_solicitud",
        "nombre_solicitante",
        "documento_identidad",
        "correo_electronico",
        "descripcion"
    ]
    
    faltantes = [campo for campo in campos_requeridos if campo not in solicitud_data or not solicitud_data[campo]]
    
    if faltantes:
        return {
            "valid": False,
            "campos_faltantes": faltantes,
            "mensaje": f"Faltan los siguientes campos requeridos: {', '.join(faltantes)}"
        }
    
    return {
        "valid": True,
        "mensaje": "Los datos de la solicitud son válidos"
    }


# Crear herramientas personalizadas para el agente
tool_crear_radicado = FunctionTool(crear_radicado)
tool_validar_datos = FunctionTool(validar_datos_solicitud)

# Definir el agente
agente_radicados = LlmAgent(
    model="gemini-2.5-flash",  # Modelo de lenguaje de Google
    name="agente_radicados",
    description="Agente especializado que ayuda a generar radicados para solicitudes de concepto ciudadano. "
                "Puede crear radicados, validar información y responder preguntas sobre el proceso.",
    instruction="""
    Eres un agente especializado en generar radicados para solicitudes de concepto ciudadano.
    
    Tu función principal es:
    1. Ayudar a los usuarios a completar solicitudes de concepto ciudadano
    2. Validar que toda la información requerida esté presente usando la herramienta validar_datos_solicitud
    3. Generar radicados con números únicos usando la herramienta crear_radicado
    4. Proporcionar información sobre el estado de los radicados
    
    Cuando un usuario solicite crear un radicado, debes:
    - Recopilar la siguiente información obligatoria:
      * Tipo de solicitud
      * Nombre completo del solicitante
      * Número de documento de identidad
      * Correo electrónico
      * Descripción detallada de la solicitud
    - Primero validar los datos con validar_datos_solicitud
    - Si la validación es exitosa, crear el radicado con crear_radicado
    - Confirmar al usuario el número de radicado generado y mostrar un resumen
    - Si falta información, solicítala de manera educada
    
    Siempre sé amable, profesional y claro en tus respuestas.
    Formatea las respuestas de manera clara y estructurada.
    """,
    tools=[tool_crear_radicado, tool_validar_datos, google_search],
)


def procesar_mensaje(mensaje: str, historial: list = None) -> str:
    """
    Procesa un mensaje del usuario usando el agente y retorna la respuesta
    
    Args:
        mensaje: Mensaje del usuario
        historial: Historial de conversación (opcional)
        
    Returns:
        Respuesta del agente
    """
    try:
        # Si hay historial, incluirlo en el contexto
        if historial:
            contexto = "\n".join([f"Usuario: {h['mensaje']}\nAgente: {h['respuesta']}" for h in historial[-5:]])
            mensaje_completo = f"{contexto}\n\nUsuario: {mensaje}"
        else:
            mensaje_completo = mensaje
        
        # Usar directamente la API de Gemini
        import google.generativeai as genai  # type: ignore
        from config import config
        
        # Configurar la API
        genai.configure(api_key=config.GOOGLE_API_KEY)
        
        # Crear el modelo
        model = genai.GenerativeModel(model_name=config.MODEL_NAME)
        
        # Generar respuesta con las instrucciones del agente
        prompt = f"""{agente_radicados.canonical_instruction}

Usuario: {mensaje_completo}

Responde como el agente de radicados. Si el usuario quiere crear un radicado, puedes usar las funciones crear_radicado() o validar_datos_solicitud() cuando sea necesario."""
        
        response = model.generate_content(prompt)
        respuesta = response.text if response.text else "No se pudo generar una respuesta."
        
        return respuesta if respuesta else "No se pudo generar una respuesta."
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Error al procesar mensaje: {e}")
        return f"Lo siento, ocurrió un error al procesar tu mensaje. Por favor, intenta nuevamente."


def main():
    """Función principal para ejecutar el agente"""
    print("=" * 60)
    print("Agente de Radicados - Concepto Ciudadano")
    print("=" * 60)
    print("\nEl agente está listo para ayudarte a generar radicados.")
    print("Escribe 'salir' o presiona Ctrl+C para terminar la sesión.\n")
    
    # Interfaz de chat simple
    historial = []
    try:
        while True:
            # Leer mensaje del usuario
            mensaje = input("Tú: ").strip()
            
            if mensaje.lower() in ['salir', 'exit', 'quit']:
                print("\nSesión terminada. ¡Hasta luego!")
                break
            
            if not mensaje:
                continue
            
            # Procesar mensaje
            respuesta = procesar_mensaje(mensaje, historial)
            
            # Mostrar respuesta
            print(f"\nAgente: {respuesta}\n")
            
            # Guardar en historial
            historial.append({
                'mensaje': mensaje,
                'respuesta': respuesta
            })
            
            # Limitar historial
            if len(historial) > 10:
                historial = historial[-10:]
                
    except KeyboardInterrupt:
        print("\n\nSesión terminada. ¡Hasta luego!")


if __name__ == "__main__":
    main()

