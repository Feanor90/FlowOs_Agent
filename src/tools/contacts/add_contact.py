#!/usr/bin/env python3
"""
Añade un nuevo contacto a la base de datos de Google Sheets.
Valida los datos antes de añadir y verifica duplicados.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Optional

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.auth.google_auth import GoogleAuth
from src.config.settings import get_settings


def validate_email(email: str) -> bool:
    """Valida formato de email."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """Valida formato de teléfono (acepta varios formatos)."""
    # Eliminar espacios y guiones para validar
    cleaned = re.sub(r'[\s\-\(\)]', '', phone)
    # Acepta números con o sin prefijo internacional
    pattern = r'^\+?[0-9]{9,15}$'
    return bool(re.match(pattern, cleaned))


def get_next_id(service, spreadsheet_id: str, sheet_name: str) -> int:
    """Obtiene el siguiente ID disponible."""
    range_name = f"{sheet_name}!A:A"
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range=range_name
    ).execute()
    
    rows = result.get('values', [])
    
    if len(rows) <= 1:
        return 1
    
    # Encontrar el ID máximo
    max_id = 0
    for row in rows[1:]:
        if row and row[0].isdigit():
            max_id = max(max_id, int(row[0]))
    
    return max_id + 1


def check_duplicate_email(service, spreadsheet_id: str, sheet_name: str, email: str) -> bool:
    """Verifica si ya existe un contacto con el mismo email."""
    range_name = f"{sheet_name}!C:C"
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range=range_name
    ).execute()
    
    rows = result.get('values', [])
    
    for row in rows[1:]:
        if row and row[0].lower() == email.lower():
            return True
    
    return False


def add_contact(
    name: str,
    email: str,
    phone: Optional[str] = None,
    company: Optional[str] = None,
    web: Optional[str] = None,
    notes: Optional[str] = None,
    skip_validation: bool = False
) -> dict:
    """
    Añade un nuevo contacto al spreadsheet.
    
    Args:
        name: Nombre completo del contacto
        email: Dirección de email
        phone: Número de teléfono (opcional)
        company: Nombre de la empresa (opcional)
        web: Página web (opcional)
        notes: Notas adicionales (opcional)
        skip_validation: Saltar validaciones
    
    Returns:
        Diccionario con resultado de la operación
    """
    settings = get_settings()
    
    if not settings.contacts_spreadsheet_id:
        return {
            'success': False,
            'error': 'CONTACTS_SPREADSHEET_ID no está configurado'
        }
    
    # Validaciones
    if not skip_validation:
        if not name or not name.strip():
            return {'success': False, 'error': 'El nombre es obligatorio'}
        
        if not email or not validate_email(email):
            return {'success': False, 'error': f'Email no válido: {email}'}
        
        if phone and not validate_phone(phone):
            return {'success': False, 'error': f'Teléfono no válido: {phone}'}
    
    # Autenticar con permisos de escritura
    auth = GoogleAuth()
    auth.authenticate_oauth(['sheets_write'])
    service = auth.build_service('sheets', 'v4')
    
    # Verificar duplicados
    if check_duplicate_email(
        service, 
        settings.contacts_spreadsheet_id, 
        settings.contacts_sheet_name, 
        email
    ):
        return {
            'success': False,
            'error': f'Ya existe un contacto con el email: {email}'
        }
    
    # Obtener siguiente ID
    next_id = get_next_id(
        service, 
        settings.contacts_spreadsheet_id, 
        settings.contacts_sheet_name
    )
    
    # Preparar datos
    new_row = [
        str(next_id),
        name.strip(),
        email.strip().lower(),
        phone.strip() if phone else '',
        company.strip() if company else '',
        web.strip() if web else '',
        notes.strip() if notes else ''
    ]
    
    # Añadir fila
    range_name = f"{settings.contacts_sheet_name}!A:G"
    body = {'values': [new_row]}
    
    result = service.spreadsheets().values().append(
        spreadsheetId=settings.contacts_spreadsheet_id,
        range=range_name,
        valueInputOption='RAW',
        insertDataOption='INSERT_ROWS',
        body=body
    ).execute()
    
    return {
        'success': True,
        'contact': {
            'id': str(next_id),
            'nombre': name.strip(),
            'email': email.strip().lower(),
            'telefono': phone.strip() if phone else '',
            'empresa': company.strip() if company else '',
            'web': web.strip() if web else '',
            'notas': notes.strip() if notes else ''
        },
        'message': f'Contacto añadido con ID: {next_id}'
    }


def main():
    parser = argparse.ArgumentParser(
        description='Añade un nuevo contacto'
    )
    parser.add_argument('--name', '-n', required=True, help='Nombre completo')
    parser.add_argument('--email', '-e', required=True, help='Email')
    parser.add_argument('--phone', '-p', help='Teléfono')
    parser.add_argument('--company', '-c', help='Empresa')
    parser.add_argument('--web', '-w', help='Página web')
    parser.add_argument('--notes', help='Notas adicionales')
    parser.add_argument('--json', action='store_true', help='Salida en formato JSON')
    parser.add_argument('--skip-validation', action='store_true', help='Saltar validaciones')
    
    args = parser.parse_args()
    
    result = add_contact(
        name=args.name,
        email=args.email,
        phone=args.phone,
        company=args.company,
        web=args.web,
        notes=args.notes,
        skip_validation=args.skip_validation
    )
    
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        if result['success']:
            contact = result['contact']
            print("✅ Contacto añadido correctamente:\n")
            print(f"   ID: {contact['id']}")
            print(f"   Nombre: {contact['nombre']}")
            print(f"   Email: {contact['email']}")
            if contact['telefono']:
                print(f"   Teléfono: {contact['telefono']}")
            if contact['empresa']:
                print(f"   Empresa: {contact['empresa']}")
            if contact['web']:
                print(f"   Web: {contact['web']}")
            if contact['notas']:
                print(f"   Notas: {contact['notas']}")
        else:
            print(f"❌ Error: {result['error']}")
            sys.exit(1)


if __name__ == '__main__':
    main()








