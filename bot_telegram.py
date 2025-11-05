"""
Bot de Telegram para el agente de radicados
"""
import logging
import asyncio
from typing import Optional
from dotenv import load_dotenv

from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

from config import config
from agents.orchestrator import Orchestrator, ToolSpec
from agents.tools.trazabilidad import generar_radicado, consultar_estado_radicado
from agents.tools.autoregulacion import recordar_pendientes
from agents.tools.informativo import explicar_tramite, listar_requisitos
from agents.tools.normatividad import consultar_normativa

# Cargar variables de entorno
load_dotenv()

# Construcción del orquestador y registro de tools
def _build_orchestrator() -> Orchestrator:
    orch = Orchestrator(model_name=config.MODEL_NAME, api_key=config.GOOGLE_API_KEY)
    orch.register_tool(ToolSpec(
        name="generar_radicado",
        description="Genera un radicado y devuelve id, fecha y estado inicial.",
        parameters_schema={
            "type": "object",
            "properties": {
                "datos_ciudadano": {"type": "object", "description": "Datos del ciudadano"}
            },
            "required": ["datos_ciudadano"]
        },
        func=generar_radicado,
    ))
    orch.register_tool(ToolSpec(
        name="consultar_estado_radicado",
        description="Consulta el estado simulado de un radicado.",
        parameters_schema={
            "type": "object",
            "properties": {"id_radicado": {"type": "string"}},
            "required": ["id_radicado"]
        },
        func=consultar_estado_radicado,
    ))
    orch.register_tool(ToolSpec(
        name="recordar_pendientes",
        description="Devuelve pendientes de autoregulación de un comercio.",
        parameters_schema={
            "type": "object",
            "properties": {"id_comercio": {"type": "string"}},
            "required": ["id_comercio"]
        },
        func=recordar_pendientes,
    ))
    orch.register_tool(ToolSpec(
        name="explicar_tramite",
        description="Explica qué es el Concepto Sanitario.",
        parameters_schema={"type": "object", "properties": {}},
        func=lambda: explicar_tramite(),
    ))
    orch.register_tool(ToolSpec(
        name="listar_requisitos",
        description="Lista requisitos por tipo de comercio.",
        parameters_schema={
            "type": "object",
            "properties": {"tipo_comercio": {"type": "string"}},
            "required": ["tipo_comercio"]
        },
        func=listar_requisitos,
    ))
    orch.register_tool(ToolSpec(
        name="consultar_normativa",
        description="Consulta normativa con RAG simulado.",
        parameters_schema={
            "type": "object",
            "properties": {"pregunta_usuario": {"type": "string"}},
            "required": ["pregunta_usuario"]
        },
        func=consultar_normativa,
    ))
    return orch


ORCH = _build_orchestrator()

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# Almacenamiento temporal de sesiones (en producción usar Redis o base de datos)
sesiones_usuarios = {}  # {user_id: {'historial': [...], 'datos_solicitud': {...}}}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /start"""
    keyboard = ReplyKeyboardMarkup(
        [
            [KeyboardButton("✅ Nuevo radicado"), KeyboardButton("🔍 Estado radicado")],
            [KeyboardButton("🧭 Autoregulación"), KeyboardButton("ℹ️ Concepto Sanitario")],
            [KeyboardButton("📋 Requisitos"), KeyboardButton("📚 Normativa")],
        ],
        resize_keyboard=True,
    )

    mensaje_bienvenida = """
🤖 *Bienvenido al Bot de Concepto Sanitario Bogotá*

Te ayudo a:
- Generar radicados y consultar estado
- Recordar pendientes de autoregulación
- Entender el trámite y requisitos
- Consultar normatividad

Usa el *menú de botones* para comenzar.
    """
    await update.message.reply_text(mensaje_bienvenida, parse_mode='Markdown', reply_markup=keyboard)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /help"""
    mensaje_ayuda = """
📋 *Ayuda - Bot de Radicados*

*¿Qué puedo hacer?*
• Crear radicados para solicitudes de concepto ciudadano
• Validar información de solicitudes
• Responder preguntas sobre el proceso de radicación

*Información requerida para crear un radicado:*
• Tipo de solicitud
• Nombre completo del solicitante
• Número de documento de identidad
• Correo electrónico
• Descripción detallada de la solicitud
• Teléfono (opcional)

*Comandos:*
/start - Mensaje de bienvenida
/help - Esta ayuda
/nuevo - Crear un nuevo radicado
/estado - Consultar estado

*Ejemplo de uso:*
1. Usa /nuevo o escribe tu solicitud
2. Te guiaré paso a paso para recopilar la información
3. Generaré un número de radicado único
4. Recibirás un resumen completo

¿Necesitas algo más?
    """
    await update.message.reply_text(mensaje_ayuda, parse_mode='Markdown')
    await start(update, context)


async def nuevo_radicado(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Inicia el proceso de creación de un nuevo radicado"""
    user_id = update.effective_user.id
    
    # Limpiar sesión anterior
    if user_id in sesiones_usuarios:
        sesiones_usuarios[user_id] = {'historial': [], 'datos_solicitud': {}}
    else:
        sesiones_usuarios[user_id] = {'historial': [], 'datos_solicitud': {}}
    
    mensaje = """
📝 *Nuevo Radicado*

Perfecto, vamos a crear un nuevo radicado. Te guiaré paso a paso.

Por favor, proporciona la siguiente información:

1️⃣ *Tipo de solicitud* (ej: Consulta sobre trámites, Concepto sobre construcción, etc.)
2️⃣ *Nombre completo del solicitante*
3️⃣ *Número de documento de identidad*
4️⃣ *Correo electrónico*
5️⃣ *Descripción detallada de la solicitud*
6️⃣ *Teléfono* (opcional)

Puedes proporcionar toda la información de una vez o paso a paso. Yo te ayudaré a completar todo lo necesario.

¿Cuál es el tipo de tu solicitud?
    """
    await update.message.reply_text(mensaje, parse_mode='Markdown')


async def estado_radicado(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Consulta el estado de un radicado"""
    mensaje = """
🔍 *Consulta de Estado*

Para consultar el estado de un radicado, por favor proporciona el número de radicado.

El formato del número de radicado es: CON-YYYYMMDD-NNNNNN

Ejemplo: CON-20241201-123456

¿Cuál es el número de radicado que deseas consultar?
    """
    await update.message.reply_text(mensaje, parse_mode='Markdown')


async def manejar_mensaje(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja todos los mensajes de texto del usuario"""
    user_id = update.effective_user.id
    mensaje_usuario = update.message.text
    
    # Mostrar indicador de escritura
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action='typing')
    
    try:
        logger.info(f"Usuario {user_id} envió: {mensaje_usuario}")

        # Botones del menú principal
        texto = mensaje_usuario.strip().lower()
        if texto == "✅ nuevo radicado".lower():
            return await nuevo_radicado(update, context)
        if texto == "🔍 estado radicado".lower():
            return await estado_radicado(update, context)
        if texto == "🧭 autoregulación".lower():
            return await update.message.reply_text("Escribe el ID del comercio (ej: COM123) para consultar pendientes.")
        if texto == "ℹ️ concepto sanitario".lower():
            return await update.message.reply_text(ORCH.process("Explica el trámite del Concepto Sanitario."))
        if texto == "📋 requisitos".lower():
            return await update.message.reply_text("¿De qué tipo de comercio deseas ver requisitos? (ej: restaurante, tienda)")
        if texto == "📚 normativa".lower():
            return await update.message.reply_text("Escribe tu pregunta sobre normatividad (ej: ¿Qué norma aplica para BPM?).")

        # Heurísticas simples según el contenido
        lower = texto
        if lower.startswith("com") and len(lower) >= 5:
            respuesta = ORCH.process(f"recordar_pendientes con id_comercio={mensaje_usuario}")
        elif lower.startswith("con-"):
            respuesta = ORCH.process(f"consultar_estado_radicado con id_radicado={mensaje_usuario}")
        elif any(p in lower for p in ["requisito", "requisitos", "restaurante", "tienda"]):
            respuesta = ORCH.process(f"listar_requisitos para tipo_comercio {mensaje_usuario}")
        elif any(p in lower for p in ["bpm", "saneamiento", "resoluci", "decreto", "norma", "normativ"]):
            respuesta = ORCH.process(f"consultar_normativa: {mensaje_usuario}")
        else:
            # Dejar que el orquestador decida
            respuesta = ORCH.process(mensaje_usuario)
        
        # Guardar en historial (mantener solo los últimos 10 mensajes)
        if user_id not in sesiones_usuarios:
            sesiones_usuarios[user_id] = {'historial': [], 'datos_solicitud': {}}
        
        sesiones_usuarios[user_id]['historial'].append({
            'mensaje': mensaje_usuario,
            'respuesta': respuesta
        })
        
        if len(sesiones_usuarios[user_id]['historial']) > 10:
            sesiones_usuarios[user_id]['historial'] = sesiones_usuarios[user_id]['historial'][-10:]
        
        # Enviar respuesta al usuario
        await update.message.reply_text(respuesta, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error al procesar mensaje: {e}", exc_info=True)
        await update.message.reply_text(
            "❌ Lo siento, ocurrió un error al procesar tu mensaje. "
            "Por favor, intenta nuevamente o usa /help para ver los comandos disponibles."
        )


async def error_handler(update: Optional[Update], context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja errores"""
    logger.error(f"Update {update} causó error {context.error}")
    
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "❌ Ocurrió un error inesperado. Por favor, intenta nuevamente."
        )


def main() -> None:
    """Función principal para iniciar el bot"""
    # Verificar que el token esté configurado
    if not config.TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN no está configurado en el archivo .env")
        print("ERROR: Debes configurar TELEGRAM_BOT_TOKEN en el archivo .env")
        return
    
    # Verificar que la API key de Google esté configurada
    if not config.GOOGLE_API_KEY:
        logger.error("GOOGLE_API_KEY no está configurada en el archivo .env")
        print("ERROR: Debes configurar GOOGLE_API_KEY en el archivo .env")
        return
    
    # Crear la aplicación
    application = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
    
    # Registrar handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("nuevo", nuevo_radicado))
    application.add_handler(CommandHandler("estado", estado_radicado))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, manejar_mensaje))
    
    # Registrar manejador de errores
    application.add_error_handler(error_handler)
    
    # Iniciar el bot
    logger.info("Bot iniciado...")
    print("=" * 60)
    print("Bot de Telegram - Agente de Radicados")
    print("=" * 60)
    print(f"Modelo: {config.MODEL_NAME}")
    print("Bot en línea y listo para recibir mensajes...")
    print("Presiona Ctrl+C para detener el bot")
    print("=" * 60)
    
    # Ejecutar el bot
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

