# Agente de Radicados - Concepto Ciudadano

Agente inteligente desarrollado con el ADK (Agent Development Kit) de Google para generar radicados de solicitudes de concepto ciudadano.

## Características

- 🤖 Agente conversacional inteligente usando Google Gemini 2.5 Flash
- 📱 Bot de Telegram integrado para acceso móvil
- 📝 Generación automática de números de radicado únicos
- ✅ Validación de datos de solicitudes
- 📋 Gestión completa del ciclo de vida de radicados
- 🔍 Búsqueda de información con Google Search integrado

## Requisitos Previos

- Python 3.8 o superior
- Cuenta de Google Cloud con acceso a Gemini API
- API Key de Google
- Token de Bot de Telegram (para usar el bot)

## Instalación

1. Clona o descarga este proyecto

2. Instala las dependencias:
```bash
pip install -r requirements.txt
```

3. Configura las variables de entorno:
```bash
cp .env.example .env
```

4. Edita el archivo `.env` y agrega tus credenciales:
```
GOOGLE_API_KEY=tu_api_key_aqui
TELEGRAM_BOT_TOKEN=tu_token_de_telegram_aqui
```

Para obtener un token de Telegram:
1. Busca `@BotFather` en Telegram
2. Envía el comando `/newbot`
3. Sigue las instrucciones para crear tu bot
4. Copia el token que te proporciona

## Uso

### Opción 1: Bot de Telegram (Recomendado)

Inicia el bot de Telegram:
```bash
python bot_telegram.py
```

El bot estará disponible en Telegram. Busca tu bot y usa los siguientes comandos:
- `/start` - Mensaje de bienvenida
- `/help` - Ver ayuda
- `/nuevo` - Crear un nuevo radicado
- `/estado` - Consultar estado de un radicado

También puedes simplemente escribir mensajes naturales al bot y te ayudará a crear radicados.

### Opción 2: Interfaz de Línea de Comandos

Ejecuta el agente directamente:
```bash
python agente_radicados.py
```

El agente iniciará una sesión interactiva donde podrás:
- Crear nuevos radicados
- Validar información de solicitudes
- Consultar sobre el proceso de radicación

### Ejemplo de Uso

1. Inicia el agente con `python agente_radicados.py`
2. El agente te preguntará por la información necesaria:
   - Tipo de solicitud
   - Nombre del solicitante
   - Documento de identidad
   - Correo electrónico
   - Descripción de la solicitud
3. Una vez completada la información, el agente generará un radicado único
4. Recibirás el número de radicado generado

### Ejemplo de Conversación

```
Usuario: Necesito crear un radicado para una solicitud de concepto ciudadano

Agente: ¡Por supuesto! Te ayudo a generar el radicado. Necesito la siguiente información:
        - Tipo de solicitud
        - Nombre completo del solicitante
        - Número de documento de identidad
        - Correo electrónico
        - Descripción detallada de la solicitud

Usuario: Tipo: Consulta sobre trámites, Nombre: Juan Pérez, Documento: 1234567890, 
         Correo: juan@example.com, Descripción: Necesito información sobre...

Agente: Perfecto, he validado la información. He generado el radicado CON-20241201-123456
        para tu solicitud. ¿Necesitas algo más?
```

## Estructura del Proyecto

```
.
├── agente_radicados.py      # Agente principal
├── bot_telegram.py          # Bot de Telegram
├── config.py                # Configuración
├── ejemplo_uso.py            # Ejemplo de uso programático
├── models/
│   └── solicitud.py         # Modelos de datos
├── utils/
│   └── generador_radicados.py  # Utilidades para generar radicados
├── requirements.txt         # Dependencias
├── .env.example            # Ejemplo de variables de entorno
└── README.md               # Este archivo
```

## Modelo de Datos

### ConceptoC Ciudadano
- `tipo_solicitud`: Tipo de solicitud
- `nombre_solicitante`: Nombre completo
- `documento_identidad`: Número de documento
- `correo_electronico`: Correo del solicitante
- `telefono`: Teléfono (opcional)
- `descripcion`: Descripción detallada
- `fecha_solicitud`: Fecha de la solicitud
- `estado`: Estado (Pendiente, En trámite, etc.)

### Radicado
- `numero_radicado`: Número único de radicado (formato: PREFIJO-YYYYMMDD-NNNNNN)
- `fecha_radicado`: Fecha de radicación
- `solicitud`: Objeto ConceptoC Ciudadano asociado
- `observaciones`: Observaciones adicionales

## Formato de Radicados

Los números de radicado siguen el formato:
```
PREFIJO-YYYYMMDD-NNNNNN
```

Ejemplo: `CON-20241201-123456`

Donde:
- `CON`: Prefijo configurable (Concepto)
- `20241201`: Fecha en formato YYYYMMDD
- `123456`: Número secuencial de 6 dígitos

## Personalización

### Cambiar el Prefijo de Radicados

Edita el archivo `.env`:
```
PREFIJO_RADICADO=TU_PREFIJO
```

O modifica directamente en `agente_radicados.py`:
```python
generador = GeneradorRadicados(prefijo="TU_PREFIJO")
```

### Cambiar el Modelo de Lenguaje

Edita el archivo `.env`:
```
MODEL_NAME=gemini-2.5-flash
```

Nota: El modelo por defecto es `gemini-2.5-flash`. Puedes usar otros modelos como `gemini-pro`, `gemini-1.5-pro`, etc.

## Solución de Problemas

### Error: "ADK de Google no está instalado"
```bash
pip install google-adk
```

### Error: "API Key no válida"
- Verifica que tu API Key esté correctamente configurada en el archivo `.env`
- Asegúrate de tener permisos para usar la API de Gemini

### Error: "Módulo no encontrado"
```bash
pip install -r requirements.txt
```

### Error: "TELEGRAM_BOT_TOKEN no está configurado"
- Verifica que hayas agregado `TELEGRAM_BOT_TOKEN` en tu archivo `.env`
- Asegúrate de haber creado un bot con BotFather y copiado el token correctamente

### El bot no responde en Telegram
- Verifica que el bot esté corriendo (`python bot_telegram.py`)
- Asegúrate de que el token sea correcto
- Verifica que tengas conexión a internet

## Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

## Licencia

Este proyecto está bajo licencia MIT.

## Soporte

Para más información sobre el ADK de Google:
- [Documentación oficial de Google ADK](https://developers.google.com/adk)
- [Documentación de Gemini API](https://ai.google.dev/docs)

