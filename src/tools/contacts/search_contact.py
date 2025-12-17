#!/usr/bin/env python3
"""
Busca contactos en la base de datos de Google Sheets.
Permite búsqueda por nombre, email, empresa o búsqueda general.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.auth.google_auth import get_authenticated_service
from src.config.settings import get_settings


def search_contact(
    name: Optional[str] = None,
    email: Optional[str] = None,
    company: Optional[str] = None,
    query: Optional[str] = None,
    exact_match: bool = False
) -> list[dict]:
    """
    Busca contactos en el spreadsheet.
    
    Args:
        name: Buscar por nombre
        email: Buscar por email
        company: Buscar por empresa
        query: Búsqueda general en todos los campos
        exact_match: Si True, requiere coincidencia exacta
    
    Returns:
        Lista de contactos encontrados
    """
    settings = get_settings()
    
    if not settings.contacts_spreadsheet_id:
        print("Error: CONTACTS_SPREADSHEET_ID no está configurado")
        return []
    
    service = get_authenticated_service('sheets')
    
    # Leer todos los datos del sheet
    range_name = f"{settings.contacts_sheet_name}!A:D"
    result = service.spreadsheets().values().get(
        spreadsheetId=settings.contacts_spreadsheet_id,
        range=range_name
    ).execute()
    
    rows = result.get('values', [])
    
    if not rows:
        print("No hay datos en el spreadsheet")
        return []
    
    # Primera fila son los encabezados
    headers = rows[0]
    contacts = []
    
    # Mapear índices de columnas (normalizar nombres)
    col_map = {}
    for i, h in enumerate(headers):
        h_lower = h.lower().strip()
        # Mapear variantes de nombres de columnas
        if 'nombre' in h_lower:
            col_map['nombre'] = i
        elif 'correo' in h_lower or 'email' in h_lower or 'mail' in h_lower:
            col_map['email'] = i
        elif 'telefono' in h_lower or 'teléfono' in h_lower or 'phone' in h_lower:
            col_map['telefono'] = i
        elif 'empresa' in h_lower or 'company' in h_lower:
            col_map['empresa'] = i
    
    for row in rows[1:]:
        # Asegurar que la fila tiene suficientes columnas
        while len(row) < len(headers):
            row.append('')
        
        contact = {
            'nombre': row[col_map.get('nombre', 0)] if 'nombre' in col_map else row[0] if len(row) > 0 else '',
            'email': row[col_map.get('email', 1)] if 'email' in col_map else row[1] if len(row) > 1 else '',
            'telefono': row[col_map.get('telefono', 2)] if 'telefono' in col_map else row[2] if len(row) > 2 else '',
            'empresa': row[col_map.get('empresa', 3)] if 'empresa' in col_map else row[3] if len(row) > 3 else '',
        }
        
        # Aplicar filtros de búsqueda
        match = False
        
        if name:
            if exact_match:
                match = contact['nombre'].lower() == name.lower()
            else:
                match = name.lower() in contact['nombre'].lower()
        
        elif email:
            if exact_match:
                match = contact['email'].lower() == email.lower()
            else:
                match = email.lower() in contact['email'].lower()
        
        elif company:
            if exact_match:
                match = contact['empresa'].lower() == company.lower()
            else:
                match = company.lower() in contact['empresa'].lower()
        
        elif query:
            # Búsqueda general en todos los campos
            query_lower = query.lower()
            match = any(
                query_lower in str(v).lower() 
                for v in contact.values()
            )
        
        else:
            # Sin filtros, devolver todos
            match = True
        
        if match:
            contacts.append(contact)
    
    return contacts


def format_contact(contact: dict) -> str:
    """Formatea un contacto para mostrar."""
    lines = [
        f"{contact['nombre']}",
        f"   Email: {contact['email']}" if contact.get('email') else None,
        f"   Teléfono: {contact['telefono']}" if contact.get('telefono') else None,
        f"   Empresa: {contact['empresa']}" if contact.get('empresa') else None,
    ]
    return '\n'.join(line for line in lines if line)


def main():
    parser = argparse.ArgumentParser(
        description='Busca contactos en la base de datos'
    )
    parser.add_argument('--name', '-n', help='Buscar por nombre')
    parser.add_argument('--email', '-e', help='Buscar por email')
    parser.add_argument('--company', '-c', help='Buscar por empresa')
    parser.add_argument('--query', '-q', help='Búsqueda general')
    parser.add_argument('--exact', action='store_true', help='Coincidencia exacta')
    parser.add_argument('--json', action='store_true', help='Salida en formato JSON')
    
    args = parser.parse_args()
    
    contacts = search_contact(
        name=args.name,
        email=args.email,
        company=args.company,
        query=args.query,
        exact_match=args.exact
    )
    
    if args.json:
        print(json.dumps(contacts, indent=2, ensure_ascii=False))
    else:
        if not contacts:
            print("No se encontraron contactos")
        elif len(contacts) == 1:
            print("Contacto encontrado:\n")
            print(format_contact(contacts[0]))
        else:
            print(f"Se encontraron {len(contacts)} contactos:\n")
            for contact in contacts:
                print(format_contact(contact))
                print()


if __name__ == '__main__':
    main()





