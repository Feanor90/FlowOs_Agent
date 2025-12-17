# 🔒 Guía de Seguridad

## ⚠️ IMPORTANTE: Protección de Credenciales

Este proyecto utiliza credenciales sensibles de Google Cloud Platform que **NUNCA** deben compartirse públicamente.

## Archivos que NUNCA Debes Subir a GitHub

| Archivo | Ubicación | Contiene | Protegido por |
|---------|-----------|----------|---------------|
| `.env` | Raíz del proyecto | ID del Spreadsheet, rutas | `.gitignore` |
| `credentials.json` | `src/config/credentials/` | Client ID, Client Secret | `.gitignore` |
| `token.json` | `src/config/credentials/` | Access token, Refresh token | `.gitignore` |
| `service_account.json` | `src/config/credentials/` | Claves de Service Account | `.gitignore` |

## ✅ Checklist Antes de Subir a GitHub

Ejecuta estos comandos antes de hacer `git push`:

### 1. Verificar qué archivos se van a subir
```bash
git status
```

### 2. Verificar que los archivos sensibles están ignorados
```bash
git check-ignore .env src/config/credentials/credentials.json src/config/credentials/token.json
```

Deberías ver los tres archivos listados. Si no aparecen, **NO SUBAS NADA** y revisa tu `.gitignore`.

### 3. Buscar credenciales en archivos tracked
```bash
git ls-files | xargs grep -i "client_id\|client_secret\|GOCSPX\|spreadsheet.*id.*=" 2>/dev/null
```

Si encuentra algo, revisa esos archivos y asegúrate de que no contienen credenciales reales.

### 4. Verificar qué archivos .json se subirían
```bash
git ls-files | grep "\.json$"
```

Solo deberían aparecer:
- `src/config/credentials/credentials.example.json` ✅
- `package.json` (si existe) ✅

**NUNCA** debe aparecer:
- `credentials.json` ❌
- `token.json` ❌
- `service_account.json` ❌

## 🚨 ¿Subiste Credenciales Accidentalmente?

Si accidentalmente subiste credenciales a GitHub, sigue estos pasos **INMEDIATAMENTE**:

### 1. NO Simplemente Borres el Archivo

Borrar el archivo en un nuevo commit NO es suficiente. Las credenciales quedan en el historial de Git y son accesibles públicamente.

### 2. Rotar TODAS las Credenciales Comprometidas

#### Para OAuth 2.0 (Client ID + Secret):
1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Ve a **APIs y servicios → Credenciales**
3. **ELIMINA** el ID de cliente OAuth comprometido
4. Crea uno nuevo
5. Descarga el nuevo `credentials.json`
6. Actualiza tu configuración local

#### Para Tokens:
1. Elimina `src/config/credentials/token.json`
2. Ejecuta `python src/tools/init_auth.py` para generar un nuevo token

#### Para Spreadsheet ID:
1. Crea una copia del Google Sheets en tu Drive
2. Actualiza `CONTACTS_SPREADSHEET_ID` en `.env` con el nuevo ID
3. Si usas Service Account, comparte el nuevo sheet con la cuenta de servicio

### 3. Limpiar el Historial de Git

**Opción A: Si el repositorio es nuevo o no importa perder el historial**
```bash
# Eliminar todo el historial de Git
rm -rf .git

# Reiniciar repositorio
git init
git add .
git commit -m "Initial commit (credenciales removidas)"
git branch -M main
git remote add origin TU_REPOSITORIO_URL
git push -u --force origin main
```

**Opción B: Usar BFG Repo-Cleaner (recomendado para repos con historial importante)**
```bash
# Instalar BFG Repo-Cleaner
# https://rtyley.github.io/bfg-repo-cleaner/

# Eliminar archivos del historial
java -jar bfg.jar --delete-files credentials.json
java -jar bfg.jar --delete-files token.json
java -jar bfg.jar --delete-files .env

# Limpiar referencias
git reflog expire --expire=now --all
git gc --prune=now --aggressive

# Force push (CUIDADO: esto reescribe el historial)
git push --force
```

### 4. Verificar GitHub

1. Ve a tu repositorio en GitHub
2. Navega al historial de commits
3. Verifica que las credenciales ya no están en ningún commit
4. Revisa la pestaña "Security" si GitHub detectó secretos

### 5. Monitorear Uso

Después de rotar credenciales:
1. Monitorea el uso de tu proyecto en Google Cloud Console
2. Revisa los logs de acceso en los próximos días
3. Habilita alertas de uso inusual

## 🛡️ Mejores Prácticas

### 1. Doble Verificación Antes de Commits
```bash
# Antes de hacer commit, revisa qué archivos vas a añadir
git diff --cached
```

### 2. Usar .gitignore Local Adicional

Crea `.git/info/exclude` para archivos personales que no quieres ni siquiera listar:
```
# Mis notas personales
notas_privadas.txt
mis_credenciales.txt
```

### 3. Pre-commit Hooks (Opcional)

Crea `.git/hooks/pre-commit`:
```bash
#!/bin/bash
# Buscar patrones de credenciales antes de commit

if git diff --cached | grep -iE "client_secret|GOCSPX|access_token"; then
    echo "⚠️  ADVERTENCIA: Posibles credenciales detectadas en el commit"
    echo "Revisa los cambios antes de continuar"
    exit 1
fi
```

### 4. Variables de Entorno en Producción

Si despliegas este proyecto:
- **NUNCA** incluyas `.env` en el despliegue
- Usa variables de entorno del sistema o servicios de secretos
- En servicios cloud: AWS Secrets Manager, Google Secret Manager, etc.

## 📚 Recursos Adicionales

- [Removing sensitive data from a repository (GitHub)](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
- [Google Cloud Security Best Practices](https://cloud.google.com/security/best-practices)
- [BFG Repo-Cleaner](https://rtyley.github.io/bfg-repo-cleaner/)
- [git-secrets](https://github.com/awslabs/git-secrets) - Previene commits con secretos

## 📧 Contacto

Si tienes dudas sobre seguridad en este proyecto, abre un issue en GitHub (sin incluir credenciales).

---

**Recuerda**: Es mejor prevenir que lamentar. Toma 2 minutos para verificar antes de cada push. 🔐

