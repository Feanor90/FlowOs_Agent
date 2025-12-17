#!/usr/bin/env python3
"""
Lee el contenido completo de un email de Gmail.
Extrae el cuerpo del mensaje, adjuntos y metadatos.
"""

import argparse
import json
import sys
import base64
from pathlib import Path
from typing import Optional
from datetime import datetime

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.auth.google_auth import get_authenticated_service


def decode_body(data: str) -> str:
    """Decodifica el cuerpo del mensaje desde base64."""
    try:
        decoded = base64.urlsafe_b64decode(data).decode('utf-8')
        return decoded
    except Exception:
        return data


def extract_body(payload: dict) -> str:
    """Extrae el cuerpo del mensaje del payload."""
    body = ''
    
    # Caso simple: body directo
    if 'body' in payload and payload['body'].get('data'):
        return decode_body(payload['body']['data'])
    
    # Caso multipart: buscar en las partes
    if 'parts' in payload:
        for part in payload['parts']:
            mime_type = part.get('mimeType', '')
            
            # Preferir texto plano
            if mime_type == 'text/plain':
                if part.get('body', {}).get('data'):
                    return decode_body(part['body']['data'])
            
            # Recurrir a HTML si no hay texto plano
            elif mime_type == 'text/html':
                if part.get('body', {}).get('data'):
                    body = decode_body(part['body']['data'])
            
            # Recursivo para multipart anidado
            elif mime_type.startswith('multipart/'):
                nested = extract_body(part)
                if nested:
                    return nested
    
    return body


def get_attachments_info(payload: dict) -> list[dict]:
    """Extrae información de los adjuntos."""
    attachments = []
    
    def process_parts(parts):
        for part in parts:
            if part.get('filename'):
                attachments.append({
                    'nombre': part['filename'],
                    'mime_type': part.get('mimeType', 'unknown'),
                    'size': part.get('body', {}).get('size', 0),
                    'attachment_id': part.get('body', {}).get('attachmentId')
                })
            if 'parts' in part:
                process_parts(part['parts'])
    
    if 'parts' in payload:
        process_parts(payload['parts'])
    
    return attachments


def read_email(
    email_id: str,
    mark_as_read: bool = False
) -> dict:
    """
    Lee el contenido completo de un email.
    
    Args:
        email_id: ID del mensaje
        mark_as_read: Marcar como leído después de leer
    
    Returns:
        Diccionario con el contenido del email
    """
    service = get_authenticated_service('gmail')
    
    # Obtener mensaje completo
    message = service.users().messages().get(
        userId='me',
        id=email_id,
        format='full'
    ).execute()
    
    # Extraer headers
    headers = {h['name']: h['value'] for h in message.get('payload', {}).get('headers', [])}
    
    # Extraer cuerpo
    body = extract_body(message.get('payload', {}))
    
    # Limpiar HTML si es necesario
    if '<html' in body.lower() or '<div' in body.lower():
        # Limpieza básica de HTML
        import re
        body = re.sub(r'<style[^>]*>.*?</style>', '', body, flags=re.DOTALL | re.IGNORECASE)
        body = re.sub(r'<script[^>]*>.*?</script>', '', body, flags=re.DOTALL | re.IGNORECASE)
        body = re.sub(r'<[^>]+>', ' ', body)
        body = re.sub(r'\s+', ' ', body).strip()
    
    # Obtener adjuntos
    attachments = get_attachments_info(message.get('payload', {}))
    
    # Parsear fecha
    date_str = headers.get('Date', '')
    try:
        for fmt in ['%a, %d %b %Y %H:%M:%S %z', '%d %b %Y %H:%M:%S %z']:
            try:
                date_parsed = datetime.strptime(date_str.split(' (')[0].strip(), fmt)
                date_formatted = date_parsed.strftime('%d/%m/%Y %H:%M')
                break
            except ValueError:
                date_formatted = date_str[:25]
    except Exception:
        date_formatted = date_str[:25] if date_str else 'Fecha desconocida'
    
    # Marcar como leído si se solicita
    if mark_as_read:
        service.users().messages().modify(
            userId='me',
            id=email_id,
            body={'removeLabelIds': ['UNREAD']}
        ).execute()
    
    labels = message.get('labelIds', [])
    
    return {
        'id': email_id,
        'thread_id': message.get('threadId'),
        'de': headers.get('From', 'Desconocido'),
        'para': headers.get('To', ''),
        'cc': headers.get('Cc', ''),
        'asunto': headers.get('Subject', '(Sin asunto)'),
        'fecha': date_formatted,
        'cuerpo': body,
        'adjuntos': attachments,
        'no_leido': 'UNREAD' in labels,
        'etiquetas': labels
    }


def main():
    parser = argparse.ArgumentParser(
        description='Lee el contenido de un email'
    )
    parser.add_argument('--email-id', '-i', required=True, help='ID del email')
    parser.add_argument('--mark-read', action='store_true', help='Marcar como leído')
    parser.add_argument('--json', action='store_true', help='Salida en formato JSON')
    
    args = parser.parse_args()
    
    try:
        email = read_email(
            email_id=args.email_id,
            mark_as_read=args.mark_read
        )
        
        if args.json:
            print(json.dumps(email, indent=2, ensure_ascii=False))
        else:
            print("=" * 60)
            print(f"📧 {email['asunto']}")
            print("=" * 60)
            print(f"De: {email['de']}")
            print(f"Para: {email['para']}")
            if email['cc']:
                print(f"CC: {email['cc']}")
            print(f"Fecha: {email['fecha']}")
            
            if email['adjuntos']:
                print(f"\n📎 Adjuntos ({len(email['adjuntos'])}):")
                for adj in email['adjuntos']:
                    size_kb = adj['size'] / 1024
                    print(f"   - {adj['nombre']} ({size_kb:.1f} KB)")
            
            print("\n" + "-" * 60)
            print(email['cuerpo'])
            print("-" * 60)
    
    except Exception as e:
        error_msg = str(e)
        if 'notFound' in error_msg.lower() or '404' in error_msg:
            error_msg = f"No se encontró el email con ID: {args.email_id}"
        
        if args.json:
            print(json.dumps({'error': error_msg}, indent=2))
        else:
            print(f"❌ Error: {error_msg}")
        sys.exit(1)


if __name__ == '__main__':
    main()








