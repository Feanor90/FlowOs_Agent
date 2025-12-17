#!/usr/bin/env python3
"""
Elimina un evento de Google Calendar.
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


def delete_event(
    event_id: str,
    calendar_id: Optional[str] = None,
    send_notifications: bool = True
) -> dict:
    """
    Elimina un evento del calendario.
    
    Args:
        event_id: ID del evento a eliminar
        calendar_id: ID del calendario
        send_notifications: Enviar notificaciones a asistentes
    
    Returns:
        Diccionario con resultado de la operación
    """
    settings = get_settings()
    service = get_authenticated_service('calendar')
    cal_id = calendar_id or settings.default_calendar_id
    
    # Obtener información del evento antes de eliminarlo
    try:
        event = service.events().get(
            calendarId=cal_id,
            eventId=event_id
        ).execute()
        
        event_title = event.get('summary', '(Sin título)')
        event_start = event['start'].get('dateTime', event['start'].get('date'))
        
    except Exception:
        event_title = None
        event_start = None
    
    # Eliminar evento
    service.events().delete(
        calendarId=cal_id,
        eventId=event_id,
        sendNotifications=send_notifications
    ).execute()
    
    return {
        'success': True,
        'deleted_event': {
            'id': event_id,
            'titulo': event_title,
            'inicio': event_start
        },
        'message': f"Evento '{event_title}' eliminado correctamente" if event_title else "Evento eliminado"
    }


def main():
    parser = argparse.ArgumentParser(
        description='Elimina un evento del calendario'
    )
    parser.add_argument('--event-id', '-i', required=True, help='ID del evento')
    parser.add_argument('--calendar', '-c', help='ID del calendario')
    parser.add_argument('--no-notify', action='store_true', help='No enviar notificaciones')
    parser.add_argument('--json', action='store_true', help='Salida en formato JSON')
    
    args = parser.parse_args()
    
    try:
        result = delete_event(
            event_id=args.event_id,
            calendar_id=args.calendar,
            send_notifications=not args.no_notify
        )
        
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            deleted = result['deleted_event']
            print("Evento eliminado:\n")
            if deleted['titulo']:
                print(f"   Título: {deleted['titulo']}")
            if deleted['inicio']:
                print(f"   Fecha: {deleted['inicio']}")
            print(f"   ID: {deleted['id']}")
    
    except Exception as e:
        error_msg = str(e)
        if 'notFound' in error_msg.lower() or '404' in error_msg:
            error_msg = f"No se encontró el evento con ID: {args.event_id}"
        
        if args.json:
            print(json.dumps({'success': False, 'error': error_msg}, indent=2))
        else:
            print(f"Error: {error_msg}")
        sys.exit(1)


if __name__ == '__main__':
    main()








