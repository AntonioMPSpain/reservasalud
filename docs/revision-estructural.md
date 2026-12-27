# Revisión estructural y auditoría de revisión con IA · Lab 2

## 1. Revisión estructural propia (`src/citas_api/servicio_citas.py`)

| Smell o principio | Dónde (línea) | Severidad | Comentario con Conventional Comments |
|---|---|---|---|
| SRP (God Class / Long Method) | `ServicioCitas` / `reservar` (líneas 29–133) | Alta | issue (blocking): mezcla validaciones de dominio, consultas SQL y envío de correos, y reservar concentra demasiada lógica en un solo método |
| DIP (Inversión de dependencias) | `__init__` (30–37), `smtplib.SMTP` (131, 172), `datetime.now()` (80, 152, 154) | Alta | issue (blocking): La clase instancia directamente PostgreSQL en lugar de recibir abstracciones inyectadas. |
| OCP / Dos fuentes de verdad | `DURACIONES` (15) vs `if esp == "cardiologia"` (88–91) | Media | suggestion: La duración de cada especialidad ya está definida y luego se vuelve a comprobar con if esp == "cardiologia" |
| DRY (Código duplicado) | Envío SMTP en `reservar` (120–133) y `cancelar` (162–174) | Media | suggestion: El bloque que construye y envía el correo por SMTP se repite |
| Acoplamiento de capas (HTTP en dominio) | `HTTPException` en `reservar` y `cancelar` (69–157) | Media | issue (non-blocking):El servicio lanza HTTPException directamente desde la lógica de negocio |

## 2. Auditoría de la revisión de la IA (E8)

| # | Comentario de la IA (resumido) | Clasificación | Prueba que lo demuestra |
|---|---|---|---|
| 1 | `ServicioCitas` es una *God Class* con 5 responsabilidades (SRP, l. 29–204) | Correcto | Verificado en `src/citas_api/servicio_citas.py`: DDL (`crear_tablas`, l. 40–65), validaciones (l. 68–91), SQL (l. 93–119), SMTP (l. 122–133) y `HTTPException` (l. 70–158). |
| 2 | Crea dependencias dentro de la clase: BD, SMTP y reloj (DIP, l. 30–38, 80, 131–133, 153–155, 172–174) | Correcto | Verificado en código: `create_engine` (l. 35), `smtplib.SMTP` (l. 131, 172) y `datetime.now()` (l. 80, 153, 155). |
| 3 | Regla de duración duplicada en `DURACIONES` y `if esp == "cardiologia"` (OCP, l. 15 y 88–91) | Correcto | Verificado en l. 15 (`DURACIONES`) y l. 88–91 (`if esp == "cardiologia": 45 else: 30`). |
| 4 | Lógica de negocio acoplada a FastAPI lanzando `HTTPException` (l. 12 y 70–158) | Correcto | Verificado en l. 12 (`from fastapi import HTTPException`) y en todos los `raise HTTPException(...)` de `reservar` y `cancelar`. |
| 5 | Código duplicado en envío SMTP y normalización de teléfono (DRY, l. 73 vs 177; 122–133 vs 163–174) | Correcto | Verificado en l. 73 y 177 (`replace(" ", "")`) y en el bloque `EmailMessage`/`smtplib.SMTP` repetido en `reservar` (l. 122–133) y `cancelar` (l. 163–174). |
| 7 | Solapamiento incompleto (`inicio = :i`) y condición de carrera en `reservar` (l. 99–119): propone cambiar la consulta ahora | Discutible |El fallo en l. 102–103 es real, pero cambiar la consulta ahora rompería la prueba de caracterización de cardiología 10:00/10:15 (tests/caracterizacion/test_reservar.py)|
| 8 | Consultas N+1 en `historial` (l. 189–203): propone sustituir por un `JOIN` ahora | Discutible | Es cierto que el bucle en l. 189–193 lanza una consulta por cada cita, pero optimizarlo ahora con un JOIN sin datos reales de latencia sería optimización prematura en mitad de una refactorización. |
| 9 | Fechas *naive* y no validar hora de fin en `reservar` (cardiología a las 19:30 termina 20:15, l. 77, 86–91, 153–155) | Discutible | Rechazar cardiología a las 19:30 rompería la prueba de caracterización de tests/caracterizacion/test_horario.py (que fija 201 y fin a las 20:15), y pasar a fechas timezone-aware alteraría el formato ISO actual. |

## 3. Comparación entre ambas revisiones

- **Qué encontré yo que la IA no vio:** En mi revisión tuve en cuenta el contexto real del proyecto: qué problemas bloquean los tests ahora mismo y qué cambios no deben tocarse durante la refactorización para no romper el comportamiento actual.
- **Qué vio la IA que yo no había señalado:** Detectó detalles técnicos y de rendimiento que yo no había marcado
- **¿Detectó la inyección SQL?:** No, ya la habíamos corregido en el Paso E5