Herramienta: Gemini(Neon) · Fecha: 27/12/2026 · Origen: chat · alumno=E006

1. Clase con múltiples responsabilidades (God Class)

Líneas: 29–204 (ServicioCitas)
Principio / regla: SRP (Single Responsibility Principle)
Gravedad: Alta
Problema: ServicioCitas concentra cinco responsabilidades distintas: creación de esquema y datos semilla, validación de reglas de negocio, persistencia SQL en PostgreSQL, envío de notificaciones por SMTP y traducción de errores a códigos HTTP.
Propuesta de cambio: Separar el módulo en capas claras: entidades y reglas puras de dominio, casos de uso (ReservarCita, CancelarCita, ConsultarHistorial), adaptadores de infraestructura (repositorio SQL y notificador SMTP) y una capa HTTP encargada únicamente de traducir entradas/salidas y errores.

2. Dependencias de infraestructura instanciadas dentro de la clase

Líneas: 30–38 (__init__), 80, 131–133, 153, 155, 172–174
Principio / regla: DIP (Dependency Inversion Principle) y testabilidad
Gravedad: Alta
Problema: La clase crea directamente el motor de SQLAlchemy (create_engine), abre conexiones smtplib.SMTP y llama al reloj global datetime.now(). Esto acopla el servicio a la infraestructura concreta y al reloj del sistema.
Propuesta de cambio: Definir interfaces mediante typing.Protocol para el repositorio de citas, el notificador y el reloj, e inyectarlos por el constructor desde un único punto de composición.

3. Regla de duración duplicada y cerrada a extensión

Líneas: 15 y 88–91
Principio / regla: OCP (Open/Closed Principle) y Single Source of Truth
Gravedad: Media
Problema: Las duraciones están declaradas en DURACIONES (línea 15), pero en reservar se vuelve a codificar la lógica con un if esp == "cardiologia": 45 else: 30. Añadir una nueva especialidad de 60 minutos obligaría a modificar ambos sitios.
Propuesta de cambio: Sustituir el bloque if/else de las líneas 88–91 por fin = inicio + timedelta(minutes=DURACIONES[esp]).

4. Acoplamiento de la lógica de negocio con FastAPI / HTTP

Líneas: 12, 70, 72, 75, 79, 81, 83, 85, 87, 111, 150, 152, 154, 156–158
Principio / regla: SRP / separación de capas (arquitectura limpia)
Gravedad: Media
Problema: El servicio importa y lanza fastapi.HTTPException con códigos HTTP (422, 404, 409). La lógica de negocio no debería conocer el protocolo de transporte.
Propuesta de cambio: Definir excepciones propias de dominio (p. ej. DatosNoValidos, SinDisponibilidad, CitaNoEncontrada, OperacionNoPermitida) y mapearlas a respuestas HTTP en la capa de la API mediante un exception handler de FastAPI.

5. Código duplicado en el envío de SMS y normalización de teléfonos

Líneas: 73 vs 177; 122–133 vs 163–174
Principio / regla: DRY (Don't Repeat Yourself)
Gravedad: Media
Problema: La construcción de EmailMessage y el envío por smtplib.SMTP se repiten casi idénticos en reservar y cancelar. Igualmente, la limpieza de espacios del teléfono (replace(" ", "")) se repite en reservar e historial.
Propuesta de cambio: Extraer el envío de notificaciones a una clase NotificadorSMTP con un método enviar(telefono, asunto, texto) y centralizar la normalización del teléfono en una función auxiliar reutilizable.

6. Creación de tablas y carga inicial dentro del constructor

Líneas: 38 y 40–65 (crear_tablas)
Principio / regla: Principio de menor sorpresa / separación entre inicialización y efectos secundarios de I/O
Gravedad: Media
Problema: Instanciar ServicioCitas() ejecuta sentencias DDL e inserciones contra la base de datos. Esto impide importar o construir el servicio sin tener PostgreSQL activo y no escala bien cuando se necesitan migraciones de esquema.
Propuesta de cambio: Sacar crear_tablas() del __init__ para invocarlo explícitamente en el arranque de la aplicación (p. ej. en el ciclo de vida lifespan de FastAPI) o migrar el esquema con Alembic.
Lógica de negocio y Rendimiento

7. Comprobación incompleta de solapamiento de citas y condición de carrera

Líneas: 99–119 (reservar)
Principio / regla: Corrección funcional y concurrencia
Gravedad: Alta
Problema: La consulta WHERE profesional_id = :p AND inicio = :i AND estado = 'activa' solo detecta citas que empiezan en el mismo instante exacto, pero permite solapar citas (p. ej., una de cardiología de 10:00 a 10:45 y otra a las 10:15 con el mismo profesional). Además, comprobar con SELECT e insertar después sin bloqueo ni restricción de exclusión en PostgreSQL permite doble reserva bajo peticiones concurrentes.
Propuesta de cambio: Comprobar solapamiento real de intervalos (inicio < :fin AND fin > :inicio) y añadir en PostgreSQL una restricción de exclusión (EXCLUDE USING gist con tsrange) o bloqueo transaccional adecuado.

8. Problema de consultas N+1 en historial

Líneas: 189–203 (historial)
Principio / regla: Rendimiento en acceso a datos (patrón N+1)
Gravedad: Media
Problema: Primero obtiene todas las citas del paciente y luego ejecuta una consulta SELECT nombre FROM profesionales WHERE id = :id por cada cita dentro del bucle for.
Propuesta de cambio: Resolver el nombre del profesional en la misma consulta inicial usando un JOIN profesionales p ON p.id = c.profesional_id.

9. Inconsistencia en validación del cierre y uso de fechas naive

Líneas: 77, 80, 86–91, 153–155
Principio / regla: Corrección en manejo de fechas/horas
Gravedad: Media
Problema: datetime.now() y datetime.fromisoformat(...) generan fechas sin zona horaria (naive), lo que puede provocar errores ante cambios de horario (DST) o si el cliente envía un timestamp con zona (Z o +01:00). Además, cancelar llama a datetime.now() dos veces (líneas 153 y 155), y reservar solo comprueba que inicio <= 19:30 sin comprobar si fin supera la hora de cierre (cardiología a las 19:30 termina a las 20:15).
Propuesta de cambio: Trabajar con fechas timezone-aware (p. ej. ZoneInfo("Europe/Madrid") o UTC), capturar ahora = reloj.ahora() una sola vez por operación y confirmar si el negocio debe validar también la hora de fin de la consulta.
Seguridad y Gestión de Recursos

10. Credenciales de base de datos hardcodeadas como valor por defecto

Líneas: 31–34
Principio / regla: Seguridad — CWE-798 (Use of Hard-coded Credentials)
Gravedad: Alta
Problema: La URL de conexión por defecto incluye usuario y contraseña en texto plano (reservasalud:reservasalud) dentro del código fuente.
Propuesta de cambio: Exigir DATABASE_URL mediante variable de entorno obligatoria en producción (o configuración externa inyectada en el arranque) sin credenciales por defecto embebidas en el código.

11. Conexión SMTP sin context manager, sin cifrado TLS y sin gestión de fallos

Líneas: 131–133 y 172–174
Principio / regla: Seguridad (transporte cifrado) y fiabilidad en gestión de recursos
Gravedad: Media
Problema: Si s.send_message(msg) lanza una excepción, nunca se ejecuta s.quit() y la conexión queda abierta; además, no se usa STARTTLS ni se contempla qué ocurre si el envío falla cuando la cita ya quedó confirmada en base de datos (inconsistencia entre estado y notificación).
Propuesta de cambio: Usar with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=10) as s:, habilitar STARTTLS cuando el servidor lo soporte (configurable por entorno) y gestionar errores de notificación (reintentos o patrón outbox / registro estructurado).
Pruebas (Testability)

12. Imposibilidad de realizar pruebas unitarias rápidas y deterministas

Líneas: 35–38, 80, 131, 153–155, 172
Principio / regla: Principios FIRST de pruebas unitarias (Fast, Isolated, Repeatable)
Gravedad: Alta
Problema: Al no inyectar dependencias ni abstraer el reloj, cualquier prueba requiere levantar PostgreSQL y un servidor SMTP, y reglas como la antelación mínima de 24 horas en cancelar (línea 155) resultan no deterministas según la hora y el día de ejecución.
Propuesta de cambio: Inyectar los puertos de repositorio, notificador y reloj para escribir pruebas unitarias en memoria con dobles (fake de repositorio, spy de notificaciones y stub de reloj fijo) que validen todas las reglas y valores límite en milisegundos.
Estilo y Mantenibilidad

13. Ausencia de anotaciones de tipo (type hints), docstrings y uso de dict sin tipar

Líneas: 30, 40, 67, 143, 176
Principio / regla: PEP 484 (tipado estático) y mantenibilidad
Gravedad: Baja
Problema: Ningún método declara tipos de parámetros ni de retorno, reservar recibe un dict arbitrario (datos) y devuelve diccionarios crudos, y los métodos públicos carecen de docstrings.
Propuesta de cambio: Añadir anotaciones de tipo completas, usar @dataclass(frozen=True) para entidades como Cita y Profesional, y validar la entrada con modelos Pydantic en la capa API.

14. Concatenación manual de cadenas y espacios en blanco sobrantes

Líneas: 124, 126–130, 165, 167–171, 179, 187
Principio / regla: PEP 8 / estilo Python idiomático
Gravedad: Baja
Problema: Los mensajes SMS se construyen concatenando con + y llamadas a str(...) en lugar de usar f-strings, lo que reduce la legibilidad. Además, las líneas 179 y 187 contienen espacios en blanco en líneas vacías (trailing whitespace).
Propuesta de cambio: Reescribir las cadenas con f-strings (p. ej. f"{inicio:%d/%m/%Y}") y ejecutar ruff check --fix y ruff format.