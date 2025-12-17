# Google Personal Agent - Asistente Personal con Claude Code

Sistema de agente personal orquestador que utiliza Claude Code para coordinar subagentes especializados en la gestión de Google Calendar, Gmail y Google Sheets (contactos).

## Características

- **Orquestador Inteligente**: Claude Code actúa como cerebro central que interpreta solicitudes y coordina subagentes
- **Subagente Calendar**: Gestión completa de Google Calendar (crear, listar, modificar, eliminar eventos)
- **Subagente Gmail**: Control de correo electrónico (leer, enviar, redactar borradores, clasificar)
- **Subagente Contacts**: Base de datos de contactos en Google Sheets (buscar, listar, añadir contactos)
- **Subagente Email Writer**: Redacción profesional de emails con tono adaptado

## 🔒 Seguridad

⚠️ **IMPORTANTE**: Este proyecto utiliza credenciales sensibles de Google Cloud Platform.

**Archivos que NUNCA debes compartir:**
- `.env` - Contiene IDs de Google Sheets
- `src/config/credentials/credentials.json` - OAuth Client ID y Secret
- `src/config/credentials/token.json` - Tokens de acceso

📖 **Lee [SECURITY.md](../SECURITY.md)** antes de subir este proyecto a GitHub o compartirlo.

## Arquitectura

```
Usuario <-> Claude Code (Orquestador)
                    |
                    v
         .claude/agents/ (Subagentes)
         ├── calendar.md
         ├── gmail.md
         └── contacts.md
                    |
                    v
         src/tools/ (Scripts Python)
                    |
                    v
         Google APIs
```

## Requisitos Previos

- Python 3.10+
- Cuenta de Google con acceso a Calendar, Gmail y Sheets
- Proyecto en Google Cloud Console con APIs habilitadas
- Claude Code instalado

## Instalación Rápida

1. Clonar el repositorio
2. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Configurar credenciales de Google (ver [SETUP.md](SETUP.md))
4. Copiar `.env.example` a `.env` y configurar variables

## Uso

Una vez configurado, puedes interactuar con el asistente a través de Claude Code:

```
"Envía un email a Juan García para concretar una reunión mañana a las 10:00"
"Muéstrame los eventos de la próxima semana"
"Lee mis últimos 5 emails y resúmelos"
"Busca el contacto de María López"
```

## Documentación

- [ARCHITECTURE.md](ARCHITECTURE.md) - Arquitectura detallada del sistema
- [SETUP.md](SETUP.md) - Guía de configuración de Google APIs
- [EXAMPLES.md](EXAMPLES.md) - Casos de uso y ejemplos

## Estructura del Proyecto

```
.claude/agents/          # Subagentes de Claude Code
src/tools/               # Scripts Python para APIs de Google
src/auth/                # Módulo de autenticación
src/config/              # Configuración y credenciales
docs/                    # Documentación
```

## Licencia

MIT License








