#!/usr/bin/env python3
"""
Crea un nuevo evento en Google Calendar.
Soporta eventos simples y reuniones con asistentes.
"""

import argparse
import json
import sys
from datetime import datetime, timedelta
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
    
    # Intentar diferentes formatos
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


def create_event(
    title: str,
    start: str,
    end: Optional[str] = None,
    duration_minutes: int = 60,
    description: Optional[str] = None,
    location: Optional[str] = None,
    attendees: Optional[List[str]] = None,
    calendar_id: Optional[str] = None,
    all_day: bool = False,
    send_notifications: bool = True
) -> dict:
    """
    Crea un nuevo evento en el calendario.
    
    Args:
        title: Título del evento
        start: Fecha/hora de inicio
        end: Fecha/hora de fin (opcional, usa duration_minutes si no se especifica)
        duration_minutes: Duración en minutos si no se especifica end
        description: Descripción del evento
        location: Ubicación
        attendees: Lista de emails de asistentes
        calendar_id: ID del calendario
        all_day: Si es evento de todo el día
        send_notifications: Enviar notificaciones a asistentes
    
    Returns:
        Diccionario con el evento creado
    """
    settings = get_settings()
    tz = ZoneInfo(settings.timezone)
    
    # Parsear fecha de inicio
    start_dt = parse_datetime(start, settings.timezone)
    
    # Calcular fecha de fin
    if end:
        end_dt = parse_datetime(end, settings.timezone)
    else:
        end_dt = start_dt + timedelta(minutes=duration_minutes)
    
    # Construir cuerpo del evento
    event_body = {
        'summary': title,
    }
    
    if all_day:
        event_body['start'] = {'date': start_dt.strftime('%Y-%m-%d')}
        event_body['end'] = {'date': end_dt.strftime('%Y-%m-%d')}
    else:
        event_body['start'] = {
            'dateTime': start_dt.isoformat(),
            'timeZone': settings.timezone
        }
        event_body['end'] = {
            'dateTime': end_dt.isoformat(),
            'timeZone': settings.timezone
        }
    
    if description:
        event_body['description'] = description
    
    if location:
        event_body['location'] = location
    
    if attendees:
        event_body['attendees'] = [{'email': email.strip()} for email in attendees]
    
    # Crear evento
    service = get_authenticated_service('calendar')
    cal_id = calendar_id or settings.default_calendar_id
    
    created_event = service.events().insert(
        calendarId=cal_id,
        body=event_body,
        sendNotifications=send_notifications
    ).execute()
    
    return {
        'success': True,
        'event': {
            'id': created_event['id'],
            'titulo': created_event.get('summary'),
            'inicio': created_event['start'].get('dateTime', created_event['start'].get('date')),
            'fin': created_event['end'].get('dateTime', created_event['end'].get('date')),
            'descripcion': created_event.get('description', ''),
            'ubicacion': created_event.get('location', ''),
            'enlace': created_event.get('htmlLink', ''),
            'asistentes': [a['email'] for a in created_event.get('attendees', [])]
        },
        'message': f"Evento '{title}' creado correctamente"
    }


def main():
    parser = argparse.ArgumentParser(
        description='Crea un nuevo evento en el calendario'
    )
    parser.add_argument('--title', '-t', required=True, help='Título del evento')
    parser.add_argument('--start', '-s', required=True, help='Fecha/hora de inicio')
    parser.add_argument('--end', '-e', help='Fecha/hora de fin')
    parser.add_argument('--duration', '-d', type=int, default=60, help='Duración en minutos')
    parser.add_argument('--description', help='Descripción del evento')
    parser.add_argument('--location', '-l', help='Ubicación')
    parser.add_argument('--attendees', '-a', help='Emails de asistentes (separados por coma)')
    parser.add_argument('--calendar', '-c', help='ID del calendario')
    parser.add_argument('--all-day', action='store_true', help='Evento de todo el día')
    parser.add_argument('--no-notify', action='store_true', help='No enviar notificaciones')
    parser.add_argument('--json', action='store_true', help='Salida en formato JSON')
    
    args = parser.parse_args()
    
    attendees = None
    if args.attendees:
        attendees = [e.strip() for e in args.attendees.split(',')]
    
    try:
        result = create_event(
            title=args.title,
            start=args.start,
            end=args.end,
            duration_minutes=args.duration,
            description=args.description,
            location=args.location,
            attendees=attendees,
            calendar_id=args.calendar,
            all_day=args.all_day,
            send_notifications=not args.no_notify
        )
        
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            event = result['event']
            print("Evento creado correctamente:\n")
            print(f"   Título: {event['titulo']}")
            print(f"   Inicio: {event['inicio']}")
            print(f"   Fin: {event['fin']}")
            if event['ubicacion']:
                print(f"   Ubicación: {event['ubicacion']}")
            if event['asistentes']:
                print(f"   Asistentes: {', '.join(event['asistentes'])}")
            print(f"\n   Enlace: {event['enlace']}")
    
    except Exception as e:
        if args.json:
            print(json.dumps({'success': False, 'error': str(e)}, indent=2))
        else:
            print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()








