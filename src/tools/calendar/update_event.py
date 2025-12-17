#!/usr/bin/env python3
"""
Modifica un evento existente en Google Calendar.
Permite actualizar título, fechas, descripción, ubicación y asistentes.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, List
from zoneinfo import ZoneInfo

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.auth.google_auth import get_authenticated_service
from src.config.settings import get_settings


def parse_datetime(dt_str: str, timezone: str) -> datetime:
    """Parsea una fecha/hora string a datetime con timezone."""
    tz = ZoneInfo(timezone)
    
    formats = [
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%dT%H:%M',
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%d %H:%M',
        '%d/%m/%Y %H:%M',
        '%d-%m-%Y %H:%M',
    ]
    
    for fmt in formats:
        try:
            dt = datetime.strptime(dt_str, fmt)
            return dt.replace(tzinfo=tz)
        except ValueError:
            continue
    
    raise ValueError(f"Formato de fecha/hora no reconocido: {dt_str}")


def update_event(
    event_id: str,
    title: Optional[str] = None,
    start: Optional[str] = None,
    end: Optional[str] = None,
    description: Optional[str] = None,
    location: Optional[str] = None,
    add_attendees: Optional[List[str]] = None,
    remove_attendees: Optional[List[str]] = None,
    calendar_id: Optional[str] = None,
    send_notifications: bool = True
) -> dict:
    """
    Actualiza un evento existente.
    
    Args:
        event_id: ID del evento a modificar
        title: Nuevo título (opcional)
        start: Nueva fecha/hora de inicio (opcional)
        end: Nueva fecha/hora de fin (opcional)
        description: Nueva descripción (opcional)
        location: Nueva ubicación (opcional)
        add_attendees: Asistentes a añadir (opcional)
        remove_attendees: Asistentes a eliminar (opcional)
        calendar_id: ID del calendario
        send_notifications: Enviar notificaciones
    
    Returns:
        Diccionario con el evento actualizado
    """
    settings = get_settings()
    service = get_authenticated_service('calendar')
    cal_id = calendar_id or settings.default_calendar_id
    
    # Obtener evento actual
    current_event = service.events().get(
        calendarId=cal_id,
        eventId=event_id
    ).execute()
    
    # Actualizar campos
    if title:
        current_event['summary'] = title
    
    if start:
        start_dt = parse_datetime(start, settings.timezone)
        if 'dateTime' in current_event['start']:
            current_event['start'] = {
                'dateTime': start_dt.isoformat(),
                'timeZone': settings.timezone
            }
        else:
            current_event['start'] = {'date': start_dt.strftime('%Y-%m-%d')}
    
    if end:
        end_dt = parse_datetime(end, settings.timezone)
        if 'dateTime' in current_event['end']:
            current_event['end'] = {
                'dateTime': end_dt.isoformat(),
                'timeZone': settings.timezone
            }
        else:
            current_event['end'] = {'date': end_dt.strftime('%Y-%m-%d')}
    
    if description is not None:
        current_event['description'] = description
    
    if location is not None:
        current_event['location'] = location
    
    # Gestionar asistentes
    current_attendees = current_event.get('attendees', [])
    current_emails = {a['email'].lower() for a in current_attendees}
    
    if add_attendees:
        for email in add_attendees:
            if email.lower() not in current_emails:
                current_attendees.append({'email': email.strip()})
                current_emails.add(email.lower())
    
    if remove_attendees:
        current_attendees = [
            a for a in current_attendees 
            if a['email'].lower() not in {e.lower() for e in remove_attendees}
        ]
    
    current_event['attendees'] = current_attendees
    
    # Actualizar evento
    updated_event = service.events().update(
        calendarId=cal_id,
        eventId=event_id,
        body=current_event,
        sendNotifications=send_notifications
    ).execute()
    
    return {
        'success': True,
        'event': {
            'id': updated_event['id'],
            'titulo': updated_event.get('summary'),
            'inicio': updated_event['start'].get('dateTime', updated_event['start'].get('date')),
            'fin': updated_event['end'].get('dateTime', updated_event['end'].get('date')),
            'descripcion': updated_event.get('description', ''),
            'ubicacion': updated_event.get('location', ''),
            'enlace': updated_event.get('htmlLink', ''),
            'asistentes': [a['email'] for a in updated_event.get('attendees', [])]
        },
        'message': 'Evento actualizado correctamente'
    }


def main():
    parser = argparse.ArgumentParser(
        description='Actualiza un evento del calendario'
    )
    parser.add_argument('--event-id', '-i', required=True, help='ID del evento')
    parser.add_argument('--title', '-t', help='Nuevo título')
    parser.add_argument('--start', '-s', help='Nueva fecha/hora de inicio')
    parser.add_argument('--end', '-e', help='Nueva fecha/hora de fin')
    parser.add_argument('--description', '-d', help='Nueva descripción')
    parser.add_argument('--location', '-l', help='Nueva ubicación')
    parser.add_argument('--add-attendees', help='Asistentes a añadir (separados por coma)')
    parser.add_argument('--remove-attendees', help='Asistentes a eliminar (separados por coma)')
    parser.add_argument('--calendar', '-c', help='ID del calendario')
    parser.add_argument('--no-notify', action='store_true', help='No enviar notificaciones')
    parser.add_argument('--json', action='store_true', help='Salida en formato JSON')
    
    args = parser.parse_args()
    
    add_attendees = None
    if args.add_attendees:
        add_attendees = [e.strip() for e in args.add_attendees.split(',')]
    
    remove_attendees = None
    if args.remove_attendees:
        remove_attendees = [e.strip() for e in args.remove_attendees.split(',')]
    
    try:
        result = update_event(
            event_id=args.event_id,
            title=args.title,
            start=args.start,
            end=args.end,
            description=args.description,
            location=args.location,
            add_attendees=add_attendees,
            remove_attendees=remove_attendees,
            calendar_id=args.calendar,
            send_notifications=not args.no_notify
        )
        
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            event = result['event']
            print("✅ Evento actualizado:\n")
            print(f"   Título: {event['titulo']}")
            print(f"   Inicio: {event['inicio']}")
            print(f"   Fin: {event['fin']}")
            if event['ubicacion']:
                print(f"   Ubicación: {event['ubicacion']}")
            if event['asistentes']:
                print(f"   Asistentes: {', '.join(event['asistentes'])}")
    
    except Exception as e:
        if args.json:
            print(json.dumps({'success': False, 'error': str(e)}, indent=2))
        else:
            print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()








