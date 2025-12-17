#!/usr/bin/env python3
"""
Lista emails de Gmail con filtros opcionales.
Soporta búsqueda por remitente, asunto, etiquetas y más.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional
import base64

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.auth.google_auth import get_authenticated_service


def list_emails(
    max_results: int = 10,
    query: Optional[str] = None,
    unread_only: bool = False,
    label_ids: Optional[list[str]] = None
) -> list[dict]:
    """
    Lista emails de la bandeja de entrada.
    
    Args:
        max_results: Número máximo de emails a retornar
        query: Consulta de búsqueda (sintaxis de Gmail)
        unread_only: Solo emails no leídos
        label_ids: Filtrar por etiquetas
    
    Returns:
        Lista de emails con información básica
    """
    service = get_authenticated_service('gmail')
    
    # Construir query
    search_query = query or ''
    if unread_only:
        search_query = f"is:unread {search_query}".strip()
    
    # Obtener lista de mensajes
    kwargs = {
        'userId': 'me',
        'maxResults': max_results,
    }
    
    if search_query:
        kwargs['q'] = search_query
    
    if label_ids:
        kwargs['labelIds'] = label_ids
    else:
        kwargs['labelIds'] = ['INBOX']
    
    results = service.users().messages().list(**kwargs).execute()
    messages = results.get('messages', [])
    
    if not messages:
        return []
    
    # Obtener detalles de cada mensaje
    emails = []
    for msg in messages:
        msg_detail = service.users().messages().get(
            userId='me',
            id=msg['id'],
            format='metadata',
            metadataHeaders=['From', 'To', 'Subject', 'Date']
        ).execute()
        
        # Extraer headers
        headers = {h['name']: h['value'] for h in msg_detail.get('payload', {}).get('headers', [])}
        
        # Parsear fecha
        date_str = headers.get('Date', '')
        try:
            # Intentar parsear la fecha
            for fmt in ['%a, %d %b %Y %H:%M:%S %z', '%d %b %Y %H:%M:%S %z']:
                try:
                    date_parsed = datetime.strptime(date_str.split(' (')[0].strip(), fmt)
                    date_formatted = date_parsed.strftime('%d/%m/%Y %H:%M')
                    break
                except ValueError:
                    date_formatted = date_str[:20]
        except Exception:
            date_formatted = date_str[:20] if date_str else 'Fecha desconocida'
        
        # Extraer snippet (preview)
        snippet = msg_detail.get('snippet', '')
        
        # Verificar si está leído
        labels = msg_detail.get('labelIds', [])
        is_unread = 'UNREAD' in labels
        
        emails.append({
            'id': msg['id'],
            'thread_id': msg['threadId'],
            'de': headers.get('From', 'Desconocido'),
            'para': headers.get('To', ''),
            'asunto': headers.get('Subject', '(Sin asunto)'),
            'fecha': date_formatted,
            'preview': snippet[:100] + '...' if len(snippet) > 100 else snippet,
            'no_leido': is_unread,
            'etiquetas': labels
        })
    
    return emails


def format_email_list(emails: list[dict]) -> str:
    """Formatea la lista de emails para mostrar."""
    if not emails:
        return "No hay emails"
    
    lines = []
    for i, email in enumerate(emails, 1):
        unread_marker = "[NO LEIDO]" if email['no_leido'] else "[Leido]"
        lines.append(f"{unread_marker} {i}. {email['asunto']}")
        lines.append(f"   De: {email['de']}")
        lines.append(f"   Fecha: {email['fecha']}")
        lines.append(f"   Preview: {email['preview']}")
        lines.append("")
    
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(
        description='Lista emails de Gmail'
    )
    parser.add_argument('--max', '-m', type=int, default=10, help='Máximo de emails')
    parser.add_argument('--query', '-q', help='Consulta de búsqueda')
    parser.add_argument('--unread', '-u', action='store_true', help='Solo no leídos')
    parser.add_argument('--from', dest='from_addr', help='Filtrar por remitente')
    parser.add_argument('--subject', '-s', help='Filtrar por asunto')
    parser.add_argument('--json', action='store_true', help='Salida en formato JSON')
    
    args = parser.parse_args()
    
    # Construir query desde argumentos
    query_parts = []
    if args.query:
        query_parts.append(args.query)
    if args.from_addr:
        query_parts.append(f'from:{args.from_addr}')
    if args.subject:
        query_parts.append(f'subject:{args.subject}')
    
    query = ' '.join(query_parts) if query_parts else None
    
    emails = list_emails(
        max_results=args.max,
        query=query,
        unread_only=args.unread
    )
    
    if args.json:
        print(json.dumps(emails, indent=2, ensure_ascii=False))
    else:
        if not emails:
            print("No hay emails que coincidan con los criterios")
        else:
            print(f"Emails encontrados ({len(emails)}):\n")
            print(format_email_list(emails))


if __name__ == '__main__':
    main()








