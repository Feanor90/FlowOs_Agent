#!/usr/bin/env python3
"""
Lista todos los contactos de la base de datos de Google Sheets.
Permite filtrar por empresa y limitar el número de resultados.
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


def list_contacts(
    company: Optional[str] = None,
    limit: Optional[int] = None
) -> list[dict]:
    """
    Lista todos los contactos del spreadsheet.
    
    Args:
        company: Filtrar por empresa (opcional)
        limit: Número máximo de contactos a retornar
    
    Returns:
        Lista de contactos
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
        
        # Filtrar por empresa si se especificó
        if company:
            if company.lower() not in contact['empresa'].lower():
                continue
        
        contacts.append(contact)
        
        # Aplicar límite si se especificó
        if limit and len(contacts) >= limit:
            break
    
    return contacts


def format_contact_table(contacts: list[dict]) -> str:
    """Formatea los contactos como tabla."""
    if not contacts:
        return "No hay contactos"
    
    # Calcular anchos de columna
    headers = ['Nombre', 'Email', 'Teléfono', 'Empresa']
    widths = [len(h) for h in headers]
    
    for c in contacts:
        widths[0] = max(widths[0], len(c['nombre'][:30]))
        widths[1] = max(widths[1], len(c['email'][:30]))
        widths[2] = max(widths[2], len(c['telefono'][:15]))
        widths[3] = max(widths[3], len(c['empresa'][:20]))
    
    # Construir tabla
    separator = '+' + '+'.join('-' * (w + 2) for w in widths) + '+'
    header_row = '| ' + ' | '.join(
        h.ljust(w) for h, w in zip(headers, widths)
    ) + ' |'
    
    lines = [separator, header_row, separator]
    
    for c in contacts:
        row = '| ' + ' | '.join([
            c['nombre'][:30].ljust(widths[0]),
            c['email'][:30].ljust(widths[1]),
            c['telefono'][:15].ljust(widths[2]),
            c['empresa'][:20].ljust(widths[3]),
        ]) + ' |'
        lines.append(row)
    
    lines.append(separator)
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(
        description='Lista todos los contactos'
    )
    parser.add_argument('--company', '-c', help='Filtrar por empresa')
    parser.add_argument('--limit', '-l', type=int, help='Límite de resultados')
    parser.add_argument('--json', action='store_true', help='Salida en formato JSON')
    
    args = parser.parse_args()
    
    contacts = list_contacts(
        company=args.company,
        limit=args.limit
    )
    
    if args.json:
        print(json.dumps(contacts, indent=2, ensure_ascii=False))
    else:
        if not contacts:
            print("📋 No hay contactos en la base de datos")
        else:
            print(f"📋 Lista de contactos ({len(contacts)} total):\n")
            print(format_contact_table(contacts))


if __name__ == '__main__':
    main()





