"""
Configuración del proyecto
"""
import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Config(BaseSettings):
    """Configuración de la aplicación"""
    
    # Google API
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    
    # Configuración de radicados
    PREFIJO_RADICADO: str = os.getenv("PREFIJO_RADICADO", "CON")
    
    # Modelo de lenguaje
    MODEL_NAME: str = os.getenv("MODEL_NAME", "gemini-2.5-flash")
    
    # Telegram Bot
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    
    class Config:
        env_file = ".env"
        case_sensitive = True


config = Config()

