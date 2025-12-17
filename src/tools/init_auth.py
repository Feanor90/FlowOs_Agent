#!/usr/bin/env python3
"""
Script de inicialización para autenticar con todos los servicios de Google.
Ejecutar una vez para obtener todos los permisos necesarios.
"""

import sys
from pathlib import Path

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.auth.google_auth import GoogleAuth


def main():
    print("=" * 60)
    print("🔐 Inicialización de Google Personal Agent")
    print("=" * 60)
    print()
    print("Este script solicitará permisos para:")
    print("  - Google Calendar (gestión de eventos)")
    print("  - Gmail (lectura y envío de emails)")
    print("  - Google Sheets (base de datos de contactos)")
    print()
    print("Se abrirá tu navegador para autorizar la aplicación.")
    print("-" * 60)
    
    auth = GoogleAuth()
    
    # Solicitar todos los permisos
    services = ['calendar', 'gmail', 'sheets']
    
    try:
        creds = auth.authenticate_oauth(services=services, force_refresh=True)
        print()
        print("=" * 60)
        print("✅ ¡Autenticación completada con éxito!")
        print("=" * 60)
        print()
        print("Permisos obtenidos:")
        print("  ✓ Google Calendar")
        print("  ✓ Gmail")
        print("  ✓ Google Sheets")
        print()
        print("El token se ha guardado. No necesitarás volver a autenticar.")
        print()
    except Exception as e:
        print(f"❌ Error durante la autenticación: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()




