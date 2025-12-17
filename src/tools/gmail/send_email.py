#!/usr/bin/env python3
"""
Envía un email a través de Gmail.
Soporta destinatarios múltiples, CC, BCC y adjuntos.
"""

import argparse
import json
import sys
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from typing import Optional, List

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.auth.google_auth import get_authenticated_service


def create_message(
    to: str,
    subject: str,
    body: str,
    cc: Optional[str] = None,
    bcc: Optional[str] = None,
    html: bool = False
) -> dict:
    """
    Crea un mensaje de email.
    
    Args:
        to: Destinatario(s)
        subject: Asunto
        body: Cuerpo del mensaje
        cc: Copia
        bcc: Copia oculta
        html: Si el cuerpo es HTML
    
    Returns:
        Mensaje codificado para la API
    """
    if html:
        message = MIMEMultipart('alternative')
        message.attach(MIMEText(body, 'html'))
    else:
        message = MIMEText(body)
    
    message['to'] = to
    message['subject'] = subject
    
    if cc:
        message['cc'] = cc
    if bcc:
        message['bcc'] = bcc
    
    # Codificar en base64 para la API
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    
    return {'raw': raw}


def send_email(
    to: str,
    subject: str,
    body: str,
    cc: Optional[str] = None,
    bcc: Optional[str] = None,
    html: bool = False,
    reply_to: Optional[str] = None
) -> dict:
    """
    Envía un email.
    
    Args:
        to: Destinatario(s) separados por coma
        subject: Asunto del email
        body: Cuerpo del mensaje
        cc: Copia (opcional)
        bcc: Copia oculta (opcional)
        html: Si el cuerpo es HTML
        reply_to: ID del mensaje al que responder (opcional)
    
    Returns:
        Diccionario con resultado del envío
    """
    service = get_authenticated_service('gmail')
    
    message = create_message(
        to=to,
        subject=subject,
        body=body,
        cc=cc,
        bcc=bcc,
        html=html
    )
    
    # Si es respuesta, añadir threadId
    if reply_to:
        # Obtener el threadId del mensaje original
        original = service.users().messages().get(
            userId='me',
            id=reply_to,
            format='minimal'
        ).execute()
        message['threadId'] = original.get('threadId')
    
    # Enviar
    sent = service.users().messages().send(
        userId='me',
        body=message
    ).execute()
    
    return {
        'success': True,
        'message_id': sent['id'],
        'thread_id': sent.get('threadId'),
        'destinatarios': {
            'to': to,
            'cc': cc,
            'bcc': bcc
        },
        'asunto': subject,
        'mensaje': 'Email enviado correctamente'
    }


def main():
    parser = argparse.ArgumentParser(
        description='Envía un email'
    )
    parser.add_argument('--to', '-t', required=True, help='Destinatario(s)')
    parser.add_argument('--subject', '-s', required=True, help='Asunto')
    parser.add_argument('--body', '-b', required=True, help='Cuerpo del mensaje')
    parser.add_argument('--cc', help='Copia')
    parser.add_argument('--bcc', help='Copia oculta')
    parser.add_argument('--html', action='store_true', help='Cuerpo en HTML')
    parser.add_argument('--reply-to', help='ID del mensaje a responder')
    parser.add_argument('--json', action='store_true', help='Salida en formato JSON')
    
    args = parser.parse_args()
    
    try:
        result = send_email(
            to=args.to,
            subject=args.subject,
            body=args.body,
            cc=args.cc,
            bcc=args.bcc,
            html=args.html,
            reply_to=args.reply_to
        )
        
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print("Email enviado correctamente:\n")
            print(f"   Para: {result['destinatarios']['to']}")
            if result['destinatarios']['cc']:
                print(f"   CC: {result['destinatarios']['cc']}")
            print(f"   Asunto: {result['asunto']}")
            print(f"   ID: {result['message_id']}")
    
    except Exception as e:
        if args.json:
            print(json.dumps({'success': False, 'error': str(e)}, indent=2))
        else:
            print(f"Error al enviar email: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()








