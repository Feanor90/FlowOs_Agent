#!/usr/bin/env python3
"""
Lista eventos del calendario de Google en un rango de fechas.
Soporta diferentes formatos de fecha y rangos predefinidos.
"""

import argparse
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.auth.google_auth import get_authenticated_service
from src.config.settings import get_settings


def parse_date(date_str: str, timezone: str) -> datetime:
    """Parsea una fecha string a datetime con timezone."""
    tz = ZoneInfo(timezone)
    
    # Intentar diferentes formatos
    formats = [
        '%Y-%m-%d',
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%dT%H:%M',
        '%d/%m/%Y',
        '%d-%m-%Y',
    ]
    
    for fmt in formats:
        try:
            dt = datetime.strptime(date_str, fmt)
            return dt.replace(tzinfo=tz)
        except ValueError:
            continue
    
    raise ValueError(f"Formato de fecha no reconocido: {date_str}")


def list_events(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    days: Optional[int] = None,
    today_only: bool = False,
    calendar_id: Optional[str] = None,
    max_results: int = 50
) -> list[dict]:
    """
    Lista eventos del calendario.
    
    Args:
        start_date: Fecha de inicio (YYYY-MM-DD)
        end_date: Fecha de fin (YYYY-MM-DD)
        days: Número de días desde hoy
        today_only: Solo eventos de hoy
        calendar_id: ID del calendario (default: primary)
        max_results: Número máximo de eventos
    
    Returns:
        Lista de eventos
    """
    settings = get_settings()
    tz = ZoneInfo(settings.timezone)
    now = datetime.now(tz)
    
    # Determinar rango de fechas
    if today_only:
        time_min = now.replace(hour=0, minute=0, second=0, microsecond=0)
        time_max = now.replace(hour=23, minute=59, second=59, microsecond=999999)
    elif days:
        time_min = now
        time_max = now + timedelta(days=days)
    elif start_date and end_date:
        time_min = parse_date(start_date, settings.timezone)
        time_max = parse_date(end_date, settings.timezone)
        # Si solo se especificó fecha, ajustar al final del día
        if time_max.hour == 0 and time_max.minute == 0:
            time_max = time_max.replace(hour=23, minute=59, second=59)
    elif start_date:
        time_min = parse_date(start_date, settings.timezone)
        time_max = time_min + timedelta(days=7)
    else:
        # Por defecto: próximos 7 días
        time_min = now
        time_max = now + timedelta(days=7)
    
    service = get_authenticated_service('calendar')
    
    cal_id = calendar_id or settings.default_calendar_id
    
    events_result = service.events().list(
        calendarId=cal_id,
        timeMin=time_min.isoformat(),
        timeMax=time_max.isoformat(),
        maxResults=max_results,
        singleEvents=True,
        orderBy='startTime'
    ).execute()
    
    events = events_result.get('items', [])
    
    # Formatear eventos
    formatted_events = []
    for event in events:
        start = event['start'].get('dateTime', event['start'].get('date'))
        end = event['end'].get('dateTime', event['end'].get('date'))
        
        formatted_events.append({
            'id': event['id'],
            'titulo': event.get('summary', '(Sin título)'),
            'inicio': start,
            'fin': end,
            'descripcion': event.get('description', ''),
            'ubicacion': event.get('location', ''),
            'asistentes': [
                a.get('email') for a in event.get('attendees', [])
            ],
            'enlace': event.get('htmlLink', ''),
            'todo_el_dia': 'date' in event['start']
        })
    
    return formatted_events


def format_event(event: dict) -> str:
    """Formatea un evento para mostrar."""
    # Parsear fechas
    if 'T' in event['inicio']:
        start = datetime.fromisoformat(event['inicio'].replace('Z', '+00:00'))
        end = datetime.fromisoformat(event['fin'].replace('Z', '+00:00'))
        time_str = f"{start.strftime('%H:%M')}-{end.strftime('%H:%M')}"
    else:
        time_str = "Todo el día"
    
    lines = [
        f"   - {time_str}: {event['titulo']}"
    ]

    if event['ubicacion']:
        lines.append(f"     Ubicación: {event['ubicacion']}")

    if event['asistentes']:
        lines.append(f"     Asistentes: {', '.join(event['asistentes'][:3])}")
        if len(event['asistentes']) > 3:
            lines[-1] += f" (+{len(event['asistentes']) - 3} más)"
    
    return '\n'.join(lines)


def group_events_by_day(events: list[dict]) -> dict:
    """Agrupa eventos por día."""
    grouped = {}
    
    for event in events:
        date_str = event['inicio'][:10]
        if date_str not in grouped:
            grouped[date_str] = []
        grouped[date_str].append(event)
    
    return grouped


def main():
    parser = argparse.ArgumentParser(
        description='Lista eventos del calendario'
    )
    parser.add_argument('--start', '-s', help='Fecha de inicio (YYYY-MM-DD)')
    parser.add_argument('--end', '-e', help='Fecha de fin (YYYY-MM-DD)')
    parser.add_argument('--days', '-d', type=int, help='Próximos N días')
    parser.add_argument('--today', '-t', action='store_true', help='Solo hoy')
    parser.add_argument('--calendar', '-c', help='ID del calendario')
    parser.add_argument('--max', '-m', type=int, default=50, help='Máximo de eventos')
    parser.add_argument('--json', action='store_true', help='Salida en formato JSON')
    
    args = parser.parse_args()
    
    events = list_events(
        start_date=args.start,
        end_date=args.end,
        days=args.days,
        today_only=args.today,
        calendar_id=args.calendar,
        max_results=args.max
    )
    
    if args.json:
        print(json.dumps(events, indent=2, ensure_ascii=False))
    else:
        if not events:
            print("Eventos: No hay eventos en el rango especificado")
        else:
            grouped = group_events_by_day(events)

            print(f"Eventos ({len(events)} total):\n")

            for date_str in sorted(grouped.keys()):
                date = datetime.fromisoformat(date_str)
                day_name = date.strftime('%A %d/%m/%Y').capitalize()
                print(f"{day_name}")

                for event in grouped[date_str]:
                    print(format_event(event))

                print()


if __name__ == '__main__':
    main()








