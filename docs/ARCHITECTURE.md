# Arquitectura del Sistema

## Visión General

El sistema está diseñado como un orquestador de agentes donde Claude Code actúa como la única IA, delegando tareas específicas a subagentes especializados que ejecutan scripts Python para interactuar con las APIs de Google.

## Componentes Principales

### 1. Orquestador Principal (CLAUDE.md)

El archivo `CLAUDE.md` en la raíz del proyecto define el comportamiento del orquestador:

- Interpreta las solicitudes del usuario en lenguaje natural
- Decide qué subagente(s) invocar según el contexto
- Coordina flujos de trabajo que involucran múltiples subagentes
- Formatea las respuestas finales al usuario
- Maneja errores y solicita confirmaciones cuando es necesario

### 2. Subagentes (.claude/agents/)

Cada subagente es un archivo Markdown con instrucciones específicas:

#### calendar.md
- **Responsabilidad**: Gestión de Google Calendar
- **Herramientas**: Scripts en `src/tools/calendar/`
- **Capacidades**:
  - Listar eventos en rangos de fechas
  - Crear eventos y reuniones
  - Modificar eventos existentes
  - Eliminar eventos
  - Buscar huecos libres en la agenda

#### gmail.md
- **Responsabilidad**: Gestión de correo electrónico
- **Herramientas**: Scripts en `src/tools/gmail/`
- **Capacidades**:
  - Listar emails con filtros
  - Leer contenido de emails
  - Enviar emails
  - Crear borradores
  - Responder a emails
  - Clasificar con etiquetas

#### contacts.md
- **Responsabilidad**: Base de datos de contactos
- **Herramientas**: Scripts en `src/tools/contacts/`
- **Capacidades**:
  - Buscar contactos por nombre
  - Buscar por email o teléfono
  - Listar todos los contactos
  - Añadir nuevos contactos
  - Actualizar información existente

### 3. Herramientas Python (src/tools/)

Scripts Python independientes que realizan operaciones específicas con las APIs de Google:

```
src/tools/
├── calendar/
│   ├── list_events.py      # Listar eventos
│   ├── create_event.py     # Crear evento
│   ├── update_event.py     # Modificar evento
│   └── delete_event.py     # Eliminar evento
├── gmail/
│   ├── list_emails.py      # Listar emails
│   ├── read_email.py       # Leer email
│   ├── send_email.py       # Enviar email
│   └── create_draft.py     # Crear borrador
└── contacts/
    ├── search_contact.py   # Buscar contacto
    ├── list_contacts.py    # Listar contactos
    └── add_contact.py      # Añadir contacto
```

### 4. Módulo de Autenticación (src/auth/)

Gestiona la autenticación con Google APIs:

- **google_auth.py**: Funciones principales de autenticación
- **token_manager.py**: Gestión de tokens OAuth (guardar, cargar, refrescar)

Soporta dos métodos:
- **OAuth 2.0**: Para uso interactivo (requiere autorización inicial en navegador)
- **Service Account**: Para automatización sin intervención del usuario

## Flujo de Datos

```
┌─────────────────────────────────────────────────────────────────┐
│                         USUARIO                                  │
│            "Envía email a Juan para reunión mañana"             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    CLAUDE CODE (Orquestador)                     │
│                         CLAUDE.md                                │
│  - Interpreta: necesita contacto + enviar email + crear evento  │
│  - Planifica: contacts → gmail → calendar                       │
└─────────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│  contacts.md    │ │    gmail.md     │ │  calendar.md    │
│                 │ │                 │ │                 │
│ search_contact  │ │   send_email    │ │  create_event   │
└─────────────────┘ └─────────────────┘ └─────────────────┘
          │                   │                   │
          ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│  Google Sheets  │ │   Gmail API     │ │ Calendar API    │
│   (Contactos)   │ │                 │ │                 │
└─────────────────┘ └─────────────────┘ └─────────────────┘
```

## Estructura de Google Sheets (Contactos)

La base de datos de contactos se almacena en un Google Sheets con la siguiente estructura:

| Columna | Descripción | Ejemplo |
|---------|-------------|---------|
| ID | Identificador único | 1 |
| Nombre | Nombre completo | Juan García |
| Email | Correo electrónico | juan@empresa.com |
| Teléfono | Número de teléfono | +34612345678 |
| Empresa | Nombre de la empresa | Empresa S.L. |
| Web | Página web | www.empresa.com |
| Notas | Notas adicionales | Cliente VIP |

## Seguridad

- Las credenciales se almacenan en `src/config/credentials/` (gitignored)
- Los tokens OAuth se guardan localmente y se refrescan automáticamente
- Se utilizan los scopes mínimos necesarios para cada API
- Las variables sensibles se gestionan mediante archivo `.env`

## Extensibilidad

El sistema está diseñado para añadir fácilmente nuevos subagentes:

1. Crear archivo `.claude/agents/nuevo_agente.md`
2. Crear scripts en `src/tools/nuevo_agente/`
3. Actualizar `CLAUDE.md` para incluir el nuevo subagente
4. Añadir scopes necesarios en la autenticación








