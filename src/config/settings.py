"""
Configuración centralizada del proyecto.
Carga variables de entorno y proporciona valores por defecto.
"""

import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv


# Cargar variables de entorno desde .env
load_dotenv()

# Directorio base del proyecto
BASE_DIR = Path(__file__).parent.parent.parent
CREDENTIALS_DIR = BASE_DIR / 'src' / 'config' / 'credentials'


@dataclass
class Settings:
    """Configuración de la aplicación."""
    
    # Rutas de credenciales
    google_credentials_path: str
    google_token_path: str
    google_service_account_path: Optional[str]
    
    # Google Sheets (Contactos)
    contacts_spreadsheet_id: str
    contacts_sheet_name: str
    
    # Google Calendar
    default_calendar_id: str
    
    # Configuración general
    timezone: str
    locale: str
    
    @classmethod
    def from_env(cls) -> 'Settings':
        """Crea una instancia de Settings desde variables de entorno."""
        return cls(
            # Credenciales
            google_credentials_path=os.getenv(
                'GOOGLE_CREDENTIALS_PATH',
                str(CREDENTIALS_DIR / 'credentials.json')
            ),
            google_token_path=os.getenv(
                'GOOGLE_TOKEN_PATH',
                str(CREDENTIALS_DIR / 'token.json')
            ),
            google_service_account_path=os.getenv(
                'GOOGLE_SERVICE_ACCOUNT_PATH',
                str(CREDENTIALS_DIR / 'service_account.json')
            ),
            
            # Contactos
            contacts_spreadsheet_id=os.getenv('CONTACTS_SPREADSHEET_ID', ''),
            contacts_sheet_name=os.getenv('CONTACTS_SHEET_NAME', 'Contactos'),
            
            # Calendar
            default_calendar_id=os.getenv('DEFAULT_CALENDAR_ID', 'primary'),
            
            # General
            timezone=os.getenv('TIMEZONE', 'Europe/Madrid'),
            locale=os.getenv('LOCALE', 'es_ES'),
        )
    
    def validate(self) -> list[str]:
        """
        Valida la configuración y retorna lista de errores.
        
        Returns:
            Lista de mensajes de error (vacía si todo es válido)
        """
        errors = []
        
        if not Path(self.google_credentials_path).exists():
            errors.append(
                f"No se encontró credentials.json en: {self.google_credentials_path}"
            )
        
        if not self.contacts_spreadsheet_id:
            errors.append(
                "CONTACTS_SPREADSHEET_ID no está configurado. "
                "Añádelo al archivo .env"
            )
        
        return errors


@lru_cache()
def get_settings() -> Settings:
    """
    Obtiene la configuración (singleton cacheado).
    
    Returns:
        Instancia de Settings
    """
    return Settings.from_env()








