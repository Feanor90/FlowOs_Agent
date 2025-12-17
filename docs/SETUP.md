# Guía de Configuración

Esta guía te ayudará a configurar las credenciales de Google necesarias para el funcionamiento del agente.

## ⚠️ ADVERTENCIA DE SEGURIDAD

**NUNCA compartas o subas a GitHub los siguientes archivos:**

| Archivo | ¿Por qué es sensible? |
|---------|----------------------|
| `.env` | Contiene el ID de tu Google Sheets y rutas personales |
| `src/config/credentials/credentials.json` | Contiene tu Client ID y Client Secret de OAuth |
| `src/config/credentials/token.json` | Contiene tus tokens de acceso a Google APIs |

Estos archivos ya están protegidos en `.gitignore`, pero **verifica siempre** antes de hacer `git push`.

📖 **Lee [SECURITY.md](../SECURITY.md)** para más información sobre cómo proteger tus credenciales.

---

## Paso 1: Crear Proyecto en Google Cloud Console

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un nuevo proyecto o selecciona uno existente
3. Anota el **ID del proyecto** para uso posterior

## Paso 2: Habilitar APIs

Habilita las siguientes APIs en tu proyecto:

1. **Google Calendar API**
   - Busca "Google Calendar API" en la biblioteca de APIs
   - Haz clic en "Habilitar"

2. **Gmail API**
   - Busca "Gmail API" en la biblioteca de APIs
   - Haz clic en "Habilitar"

3. **Google Sheets API**
   - Busca "Google Sheets API" en la biblioteca de APIs
   - Haz clic en "Habilitar"

## Paso 3: Configurar Pantalla de Consentimiento OAuth

1. Ve a "APIs y servicios" > "Pantalla de consentimiento OAuth"
2. Selecciona "Externo" (o "Interno" si tienes Google Workspace)
3. Completa la información requerida:
   - Nombre de la aplicación: "Google Personal Agent"
   - Email de soporte
   - Información de contacto del desarrollador
4. En "Scopes", añade:
   - `https://www.googleapis.com/auth/calendar`
   - `https://www.googleapis.com/auth/gmail.modify`
   - `https://www.googleapis.com/auth/spreadsheets.readonly`
5. Añade tu email como usuario de prueba (si es app externa)

## Paso 4: Crear Credenciales OAuth 2.0

1. Ve a "APIs y servicios" > "Credenciales"
2. Haz clic en "Crear credenciales" > "ID de cliente OAuth"
3. Selecciona "Aplicación de escritorio"
4. Nombre: "Google Personal Agent Desktop"
5. Haz clic en "Crear"
6. Descarga el archivo JSON de credenciales
7. Renómbralo a `credentials.json`
8. Colócalo en `src/config/credentials/credentials.json`

## Paso 5: (Opcional) Crear Service Account

Para automatización sin intervención del usuario:

1. Ve a "APIs y servicios" > "Credenciales"
2. Haz clic en "Crear credenciales" > "Cuenta de servicio"
3. Nombre: "google-personal-agent-service"
4. Haz clic en "Crear y continuar"
5. Rol: "Editor" (o roles específicos según necesidad)
6. Haz clic en "Listo"
7. En la lista de cuentas de servicio, haz clic en la que creaste
8. Ve a "Claves" > "Agregar clave" > "Crear clave nueva"
9. Selecciona JSON y descarga
10. Renómbralo a `service_account.json`
11. Colócalo en `src/config/credentials/service_account.json`

## Paso 6: Configurar Google Sheets de Contactos

1. Crea un nuevo Google Sheets en tu Drive
2. Nombra la primera hoja "Contactos"
3. Añade los encabezados en la primera fila:
   ```
   ID | Nombre | Email | Teléfono | Empresa | Web | Notas
   ```
4. Copia el ID del spreadsheet de la URL:
   ```
   https://docs.google.com/spreadsheets/d/[SPREADSHEET_ID]/edit
   ```
5. Si usas Service Account, comparte el spreadsheet con el email de la cuenta de servicio

## Paso 7: Configurar Variables de Entorno

1. Copia `.env.example` a `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edita `.env` con tus valores:
   ```
   GOOGLE_CREDENTIALS_PATH=src/config/credentials/credentials.json
   GOOGLE_TOKEN_PATH=src/config/credentials/token.json
   CONTACTS_SPREADSHEET_ID=tu_spreadsheet_id_aqui
   DEFAULT_CALENDAR_ID=primary
   ```

## Paso 8: Primera Autenticación

1. Ejecuta cualquier script que requiera autenticación:
   ```bash
   python src/tools/calendar/list_events.py
   ```

2. Se abrirá el navegador para autorizar la aplicación
3. Inicia sesión con tu cuenta de Google
4. Acepta los permisos solicitados
5. El token se guardará automáticamente para futuras ejecuciones

## Estructura Final de Credenciales

```
src/config/credentials/
├── credentials.json      # Credenciales OAuth 2.0
├── token.json           # Token generado (se crea automáticamente)
└── service_account.json # (Opcional) Credenciales de Service Account
```

## Solución de Problemas

### Error: "Access blocked: This app's request is invalid"
- Verifica que los scopes en el código coincidan con los configurados en la pantalla de consentimiento

### Error: "The caller does not have permission"
- Si usas Service Account, asegúrate de compartir los recursos (Sheets, Calendar) con el email de la cuenta de servicio

### Error: "Token has been expired or revoked"
- Elimina `token.json` y vuelve a autenticar

### Error: "Quota exceeded"
- Has superado los límites de la API. Espera o solicita aumento de cuota en Cloud Console

## Scopes Utilizados

| API | Scope | Descripción |
|-----|-------|-------------|
| Calendar | `calendar` | Acceso completo a Calendar |
| Gmail | `gmail.modify` | Leer y enviar emails |
| Sheets | `spreadsheets.readonly` | Lectura de hojas de cálculo |

Para modificar contactos en Sheets, cambia el scope a `spreadsheets` (sin readonly).

