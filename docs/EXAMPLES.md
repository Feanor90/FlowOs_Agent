# Ejemplos de Uso

Esta guía muestra ejemplos prácticos de cómo interactuar con el agente personal a través de Claude Code.

## Gestión de Calendario

### Listar eventos

```
"Muéstrame los eventos de hoy"
"¿Qué tengo programado para mañana?"
"Lista mis eventos de la próxima semana"
"¿Tengo algo el viernes por la tarde?"
```

### Crear eventos

```
"Crea una reunión mañana a las 10:00 con título 'Revisión de proyecto'"
"Agenda una cita con el dentista el lunes 15 a las 16:30"
"Programa una videollamada para el jueves de 14:00 a 15:00"
"Bloquea mi calendario el viernes de 9:00 a 13:00 para trabajo concentrado"
```

### Modificar eventos

```
"Cambia la reunión de mañana a las 11:00"
"Añade a María como asistente a la reunión del jueves"
"Actualiza la descripción del evento 'Revisión' con los puntos a tratar"
```

### Eliminar eventos

```
"Cancela la reunión del viernes"
"Elimina todos los eventos del día 20"
```

## Gestión de Email

### Leer emails

```
"Lee mis últimos 5 emails"
"¿Tengo emails sin leer?"
"Muéstrame los emails de Juan García"
"Busca emails con asunto 'factura'"
"Lee el email más reciente y resúmelo"
```

### Enviar emails

```
"Envía un email a juan@empresa.com con asunto 'Reunión' diciendo que confirmo asistencia"
"Escribe un email a María preguntando por el estado del proyecto"
"Responde al último email de Pedro confirmando la fecha"
```

### Borradores

```
"Crea un borrador de email para el cliente sobre la propuesta"
"Guarda como borrador un email de seguimiento para Ana"
```

### Clasificación

```
"Marca como importante el email de Recursos Humanos"
"Archiva todos los emails de newsletters"
```

## Gestión de Contactos

### Buscar contactos

```
"Busca el contacto de Juan García"
"¿Cuál es el email de María López?"
"Dame el teléfono de la empresa Acme"
"Busca todos los contactos de la empresa TechCorp"
```

### Listar contactos

```
"Muéstrame todos mis contactos"
"Lista los contactos que tengan email de gmail"
```

### Añadir contactos

```
"Añade un nuevo contacto: Pedro Sánchez, pedro@empresa.com, +34611222333"
"Guarda este contacto: Ana Martín de la empresa DataCorp, ana@datacorp.com"
```

## Flujos Combinados

### Programar reunión con contacto

```
"Envía un email a Juan García para concretar una reunión el próximo martes 
a las 10:00 y créala en el calendario"
```

**Flujo interno:**
1. Subagente Contacts → busca datos de Juan García
2. Subagente Gmail → redacta y envía email de convocatoria
3. Subagente Calendar → crea evento con los detalles

### Seguimiento de reunión

```
"Mira mi calendario de hoy, identifica las reuniones que tuve y envía 
un email de seguimiento a los asistentes"
```

**Flujo interno:**
1. Subagente Calendar → lista eventos de hoy
2. Subagente Contacts → obtiene emails de asistentes
3. Subagente Gmail → envía emails de seguimiento

### Resumen diario

```
"Dame un resumen de mi día: qué reuniones tengo y qué emails importantes 
he recibido"
```

**Flujo interno:**
1. Subagente Calendar → lista eventos del día
2. Subagente Gmail → lista emails recientes importantes
3. Orquestador → genera resumen consolidado

### Preparación de reunión

```
"Tengo reunión con María López mañana. Busca su información de contacto 
y los últimos emails que intercambiamos"
```

**Flujo interno:**
1. Subagente Contacts → busca datos de María López
2. Subagente Gmail → busca historial de emails con María
3. Orquestador → presenta información consolidada

## Comandos de Utilidad

### Verificar disponibilidad

```
"¿Tengo libre el jueves a las 15:00?"
"Busca un hueco de 1 hora esta semana para una reunión"
```

### Información de contacto rápida

```
"Email de Juan García"
"Teléfono de María López"
"Datos de contacto de Pedro Sánchez"
```

### Gestión de agenda

```
"¿Cuántas reuniones tengo esta semana?"
"¿Cuál es mi próximo evento?"
"¿Tengo conflictos en mi agenda de mañana?"
```

## Notas Importantes

- El agente siempre pedirá confirmación antes de enviar emails o crear eventos
- Las fechas se interpretan en lenguaje natural ("mañana", "próximo lunes", etc.)
- Si falta información, el agente preguntará los detalles necesarios
- Los emails se redactan en un tono profesional por defecto








