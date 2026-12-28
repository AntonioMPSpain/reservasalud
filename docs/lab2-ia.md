He leído la política de uso de IA de la asignatura.

# Declaración de uso de IA · Lab 2 · E006

## Entrada 1
Herramienta: Gemini
Prompt: Creame el esqueleto en bitacora y rellename lo que puedas rellenar 
Donde lo use: Después de cada sesión
Proposito: Ahorrar tiempo en crear bitácora
Que hace: Me deja los huecos para rellenar en la bitacora
Código recibido: no aplica
Evidencia de ejecución: Plantilla lab2-bitacora


## Entrada 2

- **Herramienta:** Gemini 
- **Prompt (literal, copiado tal cual):**
  genera las pruebas de "tests/caracterizacion/test_reservar.py"
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `tests/caracterizacion/test_reservar.py`
- **Dónde lo usé (parte, archivo o pregunta):** Parte E, Paso E.2, `tests/caracterizacion/test_reservar.py`
- **Propósito (para qué lo necesitaba):** implementar las pruebas de caracterización del flujo de reserva de citas, validaciones 422, 409, SMS y el comportamiento actual ante solapamiento en cardiología
- **Qué hace (con mis palabras; línea a línea si es corto):** comprueba que una cita de cardiología dura 45 minutos, que al repetir hora se asigna el siguiente profesional libre y devuelve 409 cuando no queda ninguno, que se normaliza el teléfono y se envía el SMS correcto por Mailpit, que 6 casos inválidos parametrizados devuelven 422 sin enviar SMS, y fija el comportamiento heredado actual ante el solapamiento 10:00/10:15 en cardiología.
- **Evidencia de ejecución:** salida en verde de `pytest -m caracterizacion -v` guardada en la evidencia `E6` (`docs/evidencias/lab2/E6_*.txt`)

## Entrada 3

- **Herramienta:** Gemini 
- **Prompt (literal, copiado tal cual):**
  genera las pruebas de "tests/caracterizacion/test_horario.py"
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `tests/caracterizacion/test_horario.py`
- **Dónde lo usé (parte, archivo o pregunta):** Parte E, Paso E.3, `tests/caracterizacion/test_horario.py`
- **Propósito (para qué lo necesitaba):** implementar las pruebas parametrizadas de partición de equivalencia y valores límite (EP/BVA) del horario de consulta, fin de semana y reserva de cardiología a las 19:30
- **Qué hace (con mis palabras; línea a línea si es corto):** probar los valores límite del horario de consulta (apertura en 07:45, 08:00 y 08:15; cierre en 19:15, 19:30 y 19:45, además de minutos que no son múltiplos de 15). También verifica que se devuelve 422 en fin de semana y que una cita de cardiología a las 19:30 se acepta y finaliza a las 20:15.
- **Evidencia de ejecución:** salida en verde de `pytest -m caracterizacion -v` guardada en la evidencia `E6` (`docs/evidencias/lab2/E6_*.txt`)

## Entrada 4

- **Herramienta:** Gemini 
- **Prompt (literal, copiado tal cual):**
  genera las pruebas de "tests/caracterizacion/test_cancelar_historial.py"
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `tests/caracterizacion/test_cancelar_historial.py`
- **Dónde lo usé (parte, archivo o pregunta):** Parte E, Paso E.4, `tests/caracterizacion/test_cancelar_historial.py`
- **Propósito (para qué lo necesitaba):** implementar las pruebas de caracterización de cancelación de citas, historial de paciente y listado de especialidades
- **Qué hace (con mis palabras; línea a línea si es corto):** Cubre la cancelación, el historial y las especialidades: comprueba que cancelar con más de 24 h devuelve 204 y envía SMS, que cancelar dos veces devuelve 409 y un ID inexistente 404, y que al cancelar se libera el hueco para otra reserva. En el historial verifica el orden y estado de las citas y que un paciente sin citas recibe una lista vacía, comprobar el listado devuelto por /especialidades
- **Evidencia de ejecución:** salida en verde de `pytest -m caracterizacion -v` guardada en la evidencia `E6` (`docs/evidencias/lab2/E6_*.txt`)

## Entrada 5
Herramienta: Gemini (Neon)
Prompt (literal, copiado tal cual): Actúa como revisor senior de código Python. Revisa este archivo como si fuera un Pull Request. Para cada problema indica: línea, principio o regla que incumple, gravedad (alta, media, baja) y una propuesta concreta de cambio. Incluye diseño (SOLID), seguridad, pruebas y estilo.
Código recibido (el fragmento, o la ruta del archivo donde está): no aplica (texto de revisión guardado sin retocar en docs/evidencias/lab2/E8_revision-ia.md)
Dónde lo usé (parte, archivo o pregunta): Parte F, Pasos F.2 y F.3 (docs/evidencias/lab2/E8_revision-ia.md y docs/revision-estructural.md)
Propósito (para qué lo necesitaba): obtener la revisión asistida por IA sobre src/citas_api/servicio_citas.py que pide el Paso F.2 para compararla con mi revisión estructural y auditar sus comentarios
Qué hace (con mis palabras; línea a línea si es corto): genera 14 observaciones de revisión sobre servicio_citas.py (SOLID, acoplamiento, concurrencia, N+1, fechas, seguridad, testabilidad y estilo) que luego audité contrastando 8 de ellas con el código real y las pruebas de caracterización en docs/revision-estructural.md
Evidencia de ejecución: docs/evidencias/lab2/E8_revision-ia.md y tabla de auditoría en docs/revision-estructural.md

## Entrada 6

- **Herramienta:** Gemini 
- **Prompt (literal, copiado tal cual):**
  generame los casos de uso de src/citas_api/aplicacion/citas.py
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `src/citas_api/aplicacion/citas.py` (clases `CancelarCita` y `ConsultarHistorial`, completando `ReservarCita` de la guía)
- **Dónde lo usé (parte, archivo o pregunta):** Parte G, Paso G.3, `src/citas_api/aplicacion/citas.py`
- **Propósito (para qué lo necesitaba):** implementar los casos de uso `CancelarCita` y `ConsultarHistorial` inyectando los puertos del dominio y manteniendo exactamente el comportamiento heredado
- **Qué hace (con mis palabras; línea a línea si es corto):**  `CancelarCita` busca la cita (404 si no existe), valida con `comprobar_cancelable` y el reloj inyectado, actualiza el estado a cancelada y envía el SMS; `ConsultarHistorial` quita espacios del teléfono y consulta el repositorio
- **Evidencia de ejecución:** comprobación de importación y `ruff check src/citas_api/aplicacion/`, y pruebas de caracterización y unitarias en verde (evidencias `E9` y `E10b`)

## Entrada 7

- **Herramienta:** Gemini 
- **Prompt (literal, copiado tal cual):**
  Generame los 3 adaptadores del punto G.4
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `src/citas_api/adaptadores/repositorio_sql.py`, `src/citas_api/adaptadores/notificador_smtp.py` y `src/citas_api/adaptadores/reloj_sistema.py`
- **Dónde lo usé (parte, archivo o pregunta):** Parte G, Paso G.4, carpeta `src/citas_api/adaptadores/`
- **Propósito (para qué lo necesitaba):** implementar los tres adaptadores concretos que cumplen los puertos del dominio (`RepositorioCitas`, `Notificador` y `Reloj`) usando consultas SQL parametrizadas y `with smtplib.SMTP(...)`
- **Qué hace (con mis palabras; línea a línea si es corto):** Implementa los tres adaptadores concretos que cumplen los puertos del dominio: RepositorioCitasSQL gestiona la persistencia en PostgreSQL mediante SQLAlchemy usando consultas parametrizadas; NotificadorSMTP envía los correos/SMS de confirmación y cancelación cerrando la conexión de forma segura; y RelojSistema implementa el puerto del reloj devolviendo la hora actual.
- **Evidencia de ejecución:** comprobación de importación, `ruff check src/citas_api/adaptadores/` y suite de caracterización en verde tras retirar `servicio_citas.py` (evidencia `E9`)

## Entrada 8

- **Herramienta:** Gemini 
- **Prompt (literal, copiado tal cual):**
  Generame las pruebas test_casos_de_uso.py y test_api.py
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `tests/unit/test_casos_de_uso.py` y `tests/unit/test_api.py`
- **Dónde lo usé (parte, archivo o pregunta):** Parte G, Paso G.7, carpeta `tests/unit/`
- **Propósito (para qué lo necesitaba):** implementar las pruebas unitarias con dobles (`RepositorioEnMemoria`, `NotificadorEspia` y `RelojFijo`) sin Docker, cubriendo los casos de uso, los valores límite de la regla de 24 h y la traducción de errores en la API
- **Qué hace (con mis palabras; línea a línea si es corto):** test_casos_de_uso.py prueba los casos de uso con dobles en memoria sin Docker: comprueba que cuando no hay disponibilidad no se envía SMS, que fallan las cancelaciones de citas inexistentes, pasadas o ya canceladas, los valores límite de la regla de 24 h usando RelojFijo, y la consulta del historial. test_api.py monta la app de FastAPI en memoria con esos mismos dobles para verificar que los errores de dominio se traducen correctamente a los códigos HTTP 404, 422 y 409.
- **Evidencia de ejecución:** salida en verde de `pytest -m "not caracterizacion" -v` sin Docker en la evidencia `E10b` (`docs/evidencias/lab2/E10b_*.txt`) y medición en `E10a`
<!--
Si usáis IA: borrad la línea «No he usado IA.» y copiad el bloque de abajo una vez por cada uso,
numerando las entradas (## Entrada 1, ## Entrada 2…). La entrada de ejemplo sin tocar no cuenta.
Los siete campos son obligatorios; si fue solo como tutor o para la ortografía, escribid
«no aplica» en «Código recibido» y en «Evidencia de ejecución».

## Entrada N

- **Herramienta:**
- **Prompt (literal, copiado tal cual):**
- **Código recibido (el fragmento, o la ruta del archivo donde está):**
- **Dónde lo usé (parte, archivo o pregunta):**
- **Propósito (para qué lo necesitaba):**
- **Qué hace (con mis palabras; línea a línea si es corto):**
- **Evidencia de ejecución:**
-->
