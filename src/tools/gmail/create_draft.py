#!/usr/bin/env python3
"""
Crea un borrador de email en Gmail.
El borrador se guarda y puede ser editado antes de enviar.
"""

import argparse
import json
import sys
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from typing import Optional

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.auth.google_auth import get_authenticated_service


def create_message(
    to: str,
    subject: str,
    body: str,
    cc: Optional[str] = None,
    html: bool = False
) -> dict:
    """Crea un mensaje de email."""
    if html:
        message = MIMEMultipart('alternative')
        message.attach(MIMEText(body, 'html'))
    else:
        message = MIMEText(body)
    
    message['to'] = to
    message['subject'] = subject
    
    if cc:
        message['cc'] = cc
    
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    return {'raw': raw}


def create_draft(
    to: str,
    subject: str,
    body: str,
    cc: Optional[str] = None,
    html: bool = False
) -> dict:
    """
    Crea un borrador de email.
    
    Args:
        to: Destinatario(s)
        subject: Asunto
        body: Cuerpo del mensaje
        cc: Copia (opcional)
        html: Si el cuerpo es HTML
    
    Returns:
        Diccionario con información del borrador
    """
    service = get_authenticated_service('gmail')
    
    message = create_message(
        to=to,
        subject=subject,
        body=body,
        cc=cc,
        html=html
    )
    
    draft = service.users().drafts().create(
        userId='me',
        body={'message': message}
    ).execute()
    
    return {
        'success': True,
        'draft_id': draft['id'],
        'message_id': draft['message']['id'],
        'destinatario': to,
        'asunto': subject,
        'mensaje': 'Borrador creado correctamente'
    }


def list_drafts(max_results: int = 10) -> list[dict]:
    """Lista los borradores existentes."""
    service = get_authenticated_service('gmail')
    
    results = service.users().drafts().list(
        userId='me',
        maxResults=max_results
    ).execute()
    
    drafts = results.get('drafts', [])
    
    draft_list = []
    for draft in drafts:
        # Obtener detalles del borrador
        detail = service.users().drafts().get(
            userId='me',
            id=draft['id'],
            format='metadata',
            metadataHeaders=['To', 'Subject']
        ).execute()
        
        headers = {
            h['name']: h['value'] 
            for h in detail.get('message', {}).get('payload', {}).get('headers', [])
        }
        
        draft_list.append({
            'id': draft['id'],
            'message_id': draft['message']['id'],
            'para': headers.get('To', 'Sin destinatario'),
            'asunto': headers.get('Subject', '(Sin asunto)')
        })
    
    return draft_list


def main():
    parser = argparse.ArgumentParser(
        description='Crea un borrador de email'
    )
    subparsers = parser.add_subparsers(dest='command', help='Comandos disponibles')
    
    # Subcomando: crear borrador
    create_parser = subparsers.add_parser('create', help='Crear nuevo borrador')
    create_parser.add_argument('--to', '-t', required=True, help='Destinatario')
    create_parser.add_argument('--subject', '-s', required=True, help='Asunto')
    create_parser.add_argument('--body', '-b', required=True, help='Cuerpo')
    create_parser.add_argument('--cc', help='Copia')
    create_parser.add_argument('--html', action='store_true', help='Cuerpo en HTML')
    
    # Subcomando: listar borradores
    list_parser = subparsers.add_parser('list', help='Listar borradores')
    list_parser.add_argument('--max', '-m', type=int, default=10, help='Máximo')
    
    parser.add_argument('--json', action='store_true', help='Salida en formato JSON')
    
    # Para compatibilidad con uso simple (sin subcomando)
    parser.add_argument('--to', '-t', help='Destinatario')
    parser.add_argument('--subject', '-s', help='Asunto')
    parser.add_argument('--body', '-b', help='Cuerpo')
    parser.add_argument('--cc', help='Copia')
    parser.add_argument('--html', action='store_true', help='Cuerpo en HTML')
    
    args = parser.parse_args()
    
    try:
        # Si se usan argumentos directos (sin subcomando)
        if args.to and args.subject and args.body:
            result = create_draft(
                to=args.to,
                subject=args.subject,
                body=args.body,
                cc=args.cc,
                html=args.html
            )
            
            if args.json:
                print(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                print("📝 Borrador creado correctamente:\n")
                print(f"   Para: {result['destinatario']}")
                print(f"   Asunto: {result['asunto']}")
                print(f"   ID: {result['draft_id']}")
        
        elif args.command == 'create':
            result = create_draft(
                to=args.to,
                subject=args.subject,
                body=args.body,
                cc=args.cc,
                html=args.html
            )
            
            if args.json:
                print(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                print("📝 Borrador creado correctamente:\n")
                print(f"   Para: {result['destinatario']}")
                print(f"   Asunto: {result['asunto']}")
                print(f"   ID: {result['draft_id']}")
        
        elif args.command == 'list':
            drafts = list_drafts(max_results=args.max)
            
            if args.json:
                print(json.dumps(drafts, indent=2, ensure_ascii=False))
            else:
                if not drafts:
                    print("📝 No hay borradores")
                else:
                    print(f"📝 Borradores ({len(drafts)}):\n")
                    for i, draft in enumerate(drafts, 1):
                        print(f"   {i}. {draft['asunto']}")
                        print(f"      Para: {draft['para']}")
                        print(f"      ID: {draft['id']}")
                        print()
        
        else:
            parser.print_help()
    
    except Exception as e:
        if args.json:
            print(json.dumps({'success': False, 'error': str(e)}, indent=2))
        else:
            print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()








