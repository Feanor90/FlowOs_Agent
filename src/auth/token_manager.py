"""
Gestor de tokens OAuth para Google APIs.
Maneja el almacenamiento, carga y refresco de tokens.
"""

import os
import json
from pathlib import Path
from typing import Optional
from datetime import datetime

from google.oauth2.credentials import Credentials


class TokenManager:
    """Gestiona el almacenamiento y recuperación de tokens OAuth."""
    
    def __init__(self, token_path: str):
        """
        Inicializa el gestor de tokens.
        
        Args:
            token_path: Ruta donde guardar/cargar el token
        """
        self.token_path = Path(token_path)
        self._ensure_directory()
    
    def _ensure_directory(self) -> None:
        """Asegura que el directorio del token existe."""
        self.token_path.parent.mkdir(parents=True, exist_ok=True)
    
    def save_token(self, credentials: Credentials) -> None:
        """
        Guarda las credenciales en un archivo.
        
        Args:
            credentials: Credenciales OAuth a guardar
        """
        token_data = {
            'token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'token_uri': credentials.token_uri,
            'client_id': credentials.client_id,
            'client_secret': credentials.client_secret,
            'scopes': list(credentials.scopes) if credentials.scopes else [],
            'expiry': credentials.expiry.isoformat() if credentials.expiry else None,
            'saved_at': datetime.now().isoformat()
        }
        
        with open(self.token_path, 'w') as f:
            json.dump(token_data, f, indent=2)
        
        # Permisos restrictivos para el archivo de token
        os.chmod(self.token_path, 0o600)
    
    def load_token(self) -> Optional[Credentials]:
        """
        Carga las credenciales desde el archivo.
        
        Returns:
            Credenciales si existen y son válidas, None en caso contrario
        """
        if not self.token_path.exists():
            return None
        
        try:
            with open(self.token_path, 'r') as f:
                token_data = json.load(f)
            
            # Reconstruir credenciales
            credentials = Credentials(
                token=token_data.get('token'),
                refresh_token=token_data.get('refresh_token'),
                token_uri=token_data.get('token_uri'),
                client_id=token_data.get('client_id'),
                client_secret=token_data.get('client_secret'),
                scopes=token_data.get('scopes')
            )
            
            return credentials
            
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error al cargar token: {e}")
            return None
    
    def delete_token(self) -> bool:
        """
        Elimina el archivo de token.
        
        Returns:
            True si se eliminó, False si no existía
        """
        if self.token_path.exists():
            self.token_path.unlink()
            return True
        return False
    
    def token_exists(self) -> bool:
        """Verifica si existe un token guardado."""
        return self.token_path.exists()
    
    def get_token_info(self) -> Optional[dict]:
        """
        Obtiene información sobre el token guardado.
        
        Returns:
            Diccionario con información del token o None
        """
        if not self.token_path.exists():
            return None
        
        try:
            with open(self.token_path, 'r') as f:
                token_data = json.load(f)
            
            return {
                'exists': True,
                'scopes': token_data.get('scopes', []),
                'saved_at': token_data.get('saved_at'),
                'has_refresh_token': bool(token_data.get('refresh_token')),
                'expiry': token_data.get('expiry')
            }
        except Exception:
            return {'exists': True, 'error': 'No se pudo leer el token'}








