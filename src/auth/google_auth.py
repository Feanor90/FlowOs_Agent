"""
Módulo de autenticación con Google APIs.
Soporta OAuth 2.0 para uso interactivo y Service Account para automatización.
"""

import os
from pathlib import Path
from typing import Optional, List

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google.oauth2 import service_account
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build, Resource

from .token_manager import TokenManager


# Scopes necesarios para las diferentes APIs
SCOPES = {
    'calendar': ['https://www.googleapis.com/auth/calendar'],
    'gmail': ['https://www.googleapis.com/auth/gmail.modify'],
    'sheets': ['https://www.googleapis.com/auth/spreadsheets.readonly'],
    'sheets_write': ['https://www.googleapis.com/auth/spreadsheets'],
}

# Directorio base para credenciales
CREDENTIALS_DIR = Path(__file__).parent.parent / 'config' / 'credentials'


class GoogleAuth:
    """Gestiona la autenticación con Google APIs."""
    
    def __init__(
        self,
        credentials_path: Optional[str] = None,
        token_path: Optional[str] = None,
        service_account_path: Optional[str] = None
    ):
        """
        Inicializa el gestor de autenticación.
        
        Args:
            credentials_path: Ruta al archivo credentials.json de OAuth
            token_path: Ruta donde guardar/cargar el token
            service_account_path: Ruta al archivo de service account (opcional)
        """
        self.credentials_path = credentials_path or os.getenv(
            'GOOGLE_CREDENTIALS_PATH',
            str(CREDENTIALS_DIR / 'credentials.json')
        )
        self.token_path = token_path or os.getenv(
            'GOOGLE_TOKEN_PATH',
            str(CREDENTIALS_DIR / 'token.json')
        )
        self.service_account_path = service_account_path or os.getenv(
            'GOOGLE_SERVICE_ACCOUNT_PATH',
            str(CREDENTIALS_DIR / 'service_account.json')
        )
        self.token_manager = TokenManager(self.token_path)
        self._credentials: Optional[Credentials] = None
    
    def get_scopes_for_services(self, services: List[str]) -> List[str]:
        """
        Obtiene los scopes necesarios para los servicios solicitados.
        
        Args:
            services: Lista de servicios ('calendar', 'gmail', 'sheets')
        
        Returns:
            Lista de scopes combinados
        """
        all_scopes = []
        for service in services:
            if service in SCOPES:
                all_scopes.extend(SCOPES[service])
        return list(set(all_scopes))
    
    def authenticate_oauth(
        self,
        services: List[str] = None,
        force_refresh: bool = False
    ) -> Credentials:
        """
        Autentica usando OAuth 2.0 (flujo interactivo).
        
        Args:
            services: Servicios a los que se necesita acceso
            force_refresh: Forzar nueva autenticación aunque exista token
        
        Returns:
            Credenciales válidas
        """
        if services is None:
            services = ['calendar', 'gmail', 'sheets']
        
        scopes = self.get_scopes_for_services(services)
        
        # Intentar cargar token existente
        if not force_refresh:
            creds = self.token_manager.load_token()
            if creds and creds.valid:
                self._credentials = creds
                return creds
            
            # Refrescar token si es posible
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                    self.token_manager.save_token(creds)
                    self._credentials = creds
                    return creds
                except Exception as e:
                    print(f"Error al refrescar token: {e}")
        
        # Flujo de autenticación completo
        if not os.path.exists(self.credentials_path):
            raise FileNotFoundError(
                f"No se encontró el archivo de credenciales: {self.credentials_path}\n"
                "Descarga el archivo credentials.json desde Google Cloud Console."
            )
        
        flow = InstalledAppFlow.from_client_secrets_file(
            self.credentials_path, scopes
        )
        # Puerto fijo para que coincida con la URI de redirección en Google Cloud Console
        creds = flow.run_local_server(port=8080)
        
        # Guardar token para futuras ejecuciones
        self.token_manager.save_token(creds)
        self._credentials = creds
        return creds
    
    def authenticate_service_account(
        self,
        services: List[str] = None
    ) -> Credentials:
        """
        Autentica usando Service Account (sin intervención del usuario).
        
        Args:
            services: Servicios a los que se necesita acceso
        
        Returns:
            Credenciales de service account
        """
        if services is None:
            services = ['calendar', 'gmail', 'sheets']
        
        scopes = self.get_scopes_for_services(services)
        
        if not os.path.exists(self.service_account_path):
            raise FileNotFoundError(
                f"No se encontró el archivo de service account: {self.service_account_path}"
            )
        
        creds = service_account.Credentials.from_service_account_file(
            self.service_account_path, scopes=scopes
        )
        self._credentials = creds
        return creds
    
    def get_credentials(self) -> Optional[Credentials]:
        """Retorna las credenciales actuales si existen."""
        return self._credentials
    
    def build_service(self, service_name: str, version: str) -> Resource:
        """
        Construye un servicio de Google API.
        
        Args:
            service_name: Nombre del servicio ('calendar', 'gmail', 'sheets')
            version: Versión de la API ('v3', 'v1', 'v4')
        
        Returns:
            Objeto de servicio de Google API
        """
        if not self._credentials:
            raise ValueError(
                "No hay credenciales disponibles. "
                "Llama a authenticate_oauth() o authenticate_service_account() primero."
            )
        
        return build(service_name, version, credentials=self._credentials)
    
    def get_calendar_service(self) -> Resource:
        """Obtiene el servicio de Google Calendar."""
        if not self._credentials:
            self.authenticate_oauth(['calendar'])
        return self.build_service('calendar', 'v3')
    
    def get_gmail_service(self) -> Resource:
        """Obtiene el servicio de Gmail."""
        if not self._credentials:
            self.authenticate_oauth(['gmail'])
        return self.build_service('gmail', 'v1')
    
    def get_sheets_service(self) -> Resource:
        """Obtiene el servicio de Google Sheets."""
        if not self._credentials:
            self.authenticate_oauth(['sheets'])
        return self.build_service('sheets', 'v4')


def get_authenticated_service(
    service_type: str,
    use_service_account: bool = False
) -> Resource:
    """
    Función de conveniencia para obtener un servicio autenticado.
    
    Args:
        service_type: Tipo de servicio ('calendar', 'gmail', 'sheets')
        use_service_account: Usar service account en lugar de OAuth
    
    Returns:
        Servicio de Google API autenticado
    """
    auth = GoogleAuth()
    
    if use_service_account:
        auth.authenticate_service_account([service_type])
    else:
        auth.authenticate_oauth([service_type])
    
    service_map = {
        'calendar': ('calendar', 'v3'),
        'gmail': ('gmail', 'v1'),
        'sheets': ('sheets', 'v4'),
    }
    
    if service_type not in service_map:
        raise ValueError(f"Servicio no soportado: {service_type}")
    
    name, version = service_map[service_type]
    return auth.build_service(name, version)




