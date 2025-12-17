# 🚀 Guía de Inicio Rápido

Esta guía te ayudará a configurar el proyecto en menos de 10 minutos.

## Requisitos Previos

- Python 3.10 o superior
- Cuenta de Google
- Proyecto en Google Cloud Console (con APIs habilitadas)

## Paso 1: Clonar el Repositorio

```bash
git clone https://github.com/TU_USUARIO/FlowOS_Agent.git
cd FlowOS_Agent
```

## Paso 2: Crear Entorno Virtual

```bash
# Crear entorno virtual
python -m venv venv

# Activar (Windows)
.\venv\Scripts\Activate

# Activar (Mac/Linux)
source venv/bin/activate
```

## Paso 3: Instalar Dependencias

```bash
pip install -r requirements.txt
```

## Paso 4: Configurar Variables de Entorno

```bash
# Copiar plantilla
copy .env.example .env    # Windows
cp .env.example .env      # Mac/Linux
```

Edita `.env` y completa:
```env
CONTACTS_SPREADSHEET_ID=TU_ID_DE_GOOGLE_SHEETS_AQUI
```

## Paso 5: Configurar Credenciales de Google

### 5.1 Descargar Credenciales

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Asegúrate de tener habilitadas:
   - Google Calendar API
   - Gmail API
   - Google Sheets API
3. Ve a **APIs y servicios → Credenciales**
4. Crea **ID de cliente OAuth 2.0** (Aplicación de escritorio)
5. Descarga el archivo JSON
6. Guárdalo como `src/config/credentials/credentials.json`

### 5.2 Configurar URIs de Redirección

En Google Cloud Console, añade estas URIs autorizadas:
```
http://localhost
http://localhost:8080
http://localhost:8080/
```

## Paso 6: Crear Google Sheets de Contactos

1. Crea un nuevo Google Sheets
2. Nombra la primera hoja "Hoja 1" (o el nombre que prefieras)
3. Añade estos encabezados en la primera fila:
   ```
   Nombre | Correo Electronico | Telefono | Empresa
   ```
4. Copia el ID del spreadsheet de la URL:
   ```
   https://docs.google.com/spreadsheets/d/[ESTE_ES_EL_ID]/edit
   ```
5. Pégalo en `.env` como `CONTACTS_SPREADSHEET_ID`

## Paso 7: Primera Autenticación

```bash
python src/tools/init_auth.py
```

Esto abrirá tu navegador para autorizar la aplicación. Acepta todos los permisos solicitados.

## Paso 8: Verificar Instalación

### Probar Calendar
```bash
python src/tools/calendar/list_events.py --today
```

### Probar Gmail
```bash
python src/tools/gmail/list_emails.py --max 3
```

### Probar Contactos
```bash
python src/tools/contacts/list_contacts.py --limit 5
```

Si todo funciona, ¡ya está listo! 🎉

## Paso 9: Usar con Claude Code

Abre el proyecto en Claude Code y prueba:

```
"Muéstrame mis eventos de esta semana"
"Lee mis últimos 3 emails"
"Busca el contacto de [Nombre]"
"Redacta un email a [Nombre] sobre [tema]"
```

## Solución de Problemas Comunes

### Error: "No se encontró credentials.json"
- Verifica que el archivo está en `src/config/credentials/credentials.json`
- Asegúrate de que descargaste el archivo correcto de Google Cloud Console

### Error: "Access blocked: redirect_uri_mismatch"
- Verifica que añadiste las URIs de redirección en Google Cloud Console
- Espera 5-10 minutos para que los cambios se propaguen

### Error: "Unable to parse range: Clientes!A:G"
- Verifica que el nombre de la hoja en `.env` coincide con tu Google Sheets
- Por defecto debe ser "Hoja 1"

### Error: "Insufficient Permission"
- Elimina `src/config/credentials/token.json`
- Ejecuta `python src/tools/init_auth.py` de nuevo
- Asegúrate de aceptar todos los permisos en el navegador

## Próximos Pasos

- 📖 Lee [SETUP.md](SETUP.md) para configuración detallada
- 📚 Revisa [EXAMPLES.md](EXAMPLES.md) para ver casos de uso
- 🏗️ Lee [ARCHITECTURE.md](ARCHITECTURE.md) para entender el sistema
- 🔒 **IMPORTANTE**: Lee [SECURITY.md](../SECURITY.md) antes de compartir el proyecto

## Recursos

- [Documentación de Google Calendar API](https://developers.google.com/calendar)
- [Documentación de Gmail API](https://developers.google.com/gmail/api)
- [Documentación de Google Sheets API](https://developers.google.com/sheets/api)
- [Claude Code](https://claude.ai/code)

## ¿Necesitas Ayuda?

Abre un issue en GitHub con:
- Descripción del problema
- Logs de error (sin credenciales)
- Pasos para reproducir el error

