# Bitácora del Lab 2 · ReservaSalud

## Sesión 1 (Partes 0 a C)

### Parte 0 — Entorno del equipo

Salidas obtenidas en WSL2 Ubuntu 24.04 (evidencia `E1`):

```text
Python 3.12.3
Docker version 29.10.2, build 57d3ebd
Docker Compose version v5.8.1
GNU Make 4.3
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

- **Versión de Docker Compose y motivo de pedir 2.x o posterior:** La guía pide la versión 2.x o posterior porque a partir de esa rama se sustituyó el antiguo binario en Python (docker-compose v1, ya obsoleto y sin soporte) por el plugin oficial en Go (docker compose), que soporta la especificación moderna de Compose

### Parte A — Repositorio, protección de `main` y política de IA

- Repositorio público creado en `AntonioMPSpain/reservasalud` con los 15 commits iniciales y etiqueta `lab2-inicio`.
- Plantilla de PR, Dependabot, revisor (`antoniompucam`) y ruleset `main protegida` (evidencias `E2` y `E2b`).
- **Política de uso de IA (sección 4.5):** La política distingue ambos casos para asegurar la autoría técnica, mantener un historial de Git que refleje decisiones propias de ingeniería.

### Parte B — Puesta en marcha y dominio

- Servicios arrancados con Docker Compose (puertos locales `18000` API, `18025` Mailpit, `15432` PostgreSQL, `11025` SMTP). Reserva, historial y SMS comprobados en evidencia `E3`.

#### Reglas de negocio encontradas en `src/citas_api/servicio_citas.py` (Paso B.3)

**`reservar`:**
- Especialidad no incluida en `DURACIONES` → `422` · `"Especialidad desconocida"`
- Falta `paciente` o `telefono` → `422` · `"Faltan datos del paciente"`
- Teléfono (sin espacios y sin `+` inicial) no numérico o longitud < 9 → `422` · `"Teléfono no válido"`
- Fecha `inicio` no válida en formato ISO → `422` · `"Fecha no válida"`
- `inicio < datetime.now()` → `422` · `"No se puede reservar en el pasado"`
- Sábado o domingo (`weekday() >= 5`) → `422` · `"La consulta no abre en fin de semana"`
- Minuto no múltiplo de 15 o segundos distintos de 0 → `422` · `"Las citas empiezan cada 15 minutos"`
- Hora anterior a `08:00` o posterior a `19:30` → `422` · `"Fuera del horario de consulta"`
- Duración: `45 min` para `cardiologia`, `30 min` para `dermatologia` y `medicina_general`
- Todos los profesionales de esa especialidad ocupados a esa hora → `409` · `"No hay profesionales libres"`

**`cancelar`:**
- ID de cita no encontrado → `404` · `"La cita no existe"`
- Estado distinto de `"activa"` → `409` · `"La cita ya estaba cancelada"`
- `inicio < datetime.now()` → `409` · `"La cita ya ha pasado"`
- `inicio - datetime.now() < 24 h` → `409` · `"Solo se puede cancelar con 24 horas de antelación"`

- **Pruebas de rechazo realizadas en `/docs`:** 

    1. Especialidad no registrada ("alergología") → 422 Unprocessable Entity ("Especialidad desconocida").
    2. Fecha en sábado o domingo → 422 Unprocessable Entity ("La consulta no abre en fin de semana").
    3. Varias reservas a la misma hora en una especialidad sin más profesionales libres → 409 Conflict ("No hay profesionales libres").

#### Mapa de componentes (Paso B.4)

```text
Navegador / curl  ──►  main.py (FastAPI)  ──►  ServicioCitas
                                                  ├──► [ROJA] PostgreSQL (create_engine)
                                                  ├──► [ROJA] SMTP / Mailpit (smtplib.SMTP)
                                                  └──► [ROJA] Reloj del sistema (datetime.now())
```

- **Flechas rojas y consecuencias para las pruebas:** De ServicioCitas salen 3 flechas rojas hacia dependencias externas acopladas directamente en la lógica de negocio: PostgreSQL (create_engine), el servidor SMTP / Mailpit (smtplib.SMTP) y el reloj del sistema (datetime.now()). Esto hace imposible probar reservar de forma unitaria sin arrancar Docker, ya que cualquier ejecución intenta conectarse a una base de datos real, enviar notificaciones por red y depende de la fecha y hora actuales del equipo, volviendo las pruebas lentas, frágiles y no deterministas.

### Parte C — Diagnóstico y línea base (evidencias `E4` y `E5`)

#### C.1 — Línea base en SonarQube Cloud (`main`, evidencia `E4`)

| Medida (dónde está) | Valor | Qué dice |
|---|---|---|
| Lines of Code (Overview) | `431` | Tamaño real del código fuente analizado (sin comentarios ni líneas en blanco); es una base de código pequeña. |
| Maintainability rating y nº de issues (Overview) | `A` · `25` | El código tiene buena legibilidad general, aunque acumula varios avisos menores |
| Technical Debt (Measures → Maintainability) | `36 min` | Tiempo estimado por SonarQube para corregir todos los problemas de mantenibilidad detectados. |
| Technical Debt Ratio (Measures → Maintainability) | `0.3 %` | Porcentaje que representa esa deuda respecto al coste estimado de desarrollar todo el proyecto desde cero. |
| Security issues y Security Hotspots (Overview) | `7` issues · `0` hotspots | Existen 7 vulnerabilidades confirmadas en el código que deben corregirse antes de pasar a producción. |
| Duplications (Overview) | `0.0 %` | No se detectan bloques de código duplicados . |

#### C.2 — Complejidad ciclomática `V(G)`

- **Cálculo manual de `ServicioCitas.cancelar`:** tiene 4 sentencias `if` (sin `for`, `while` ni `except`) → $P = 4 \Rightarrow V(G) = P + 1 = 4 + 1 = 5$ (coincide con Ruff).
- **Valores de Ruff (`--select C901 --config 'lint.mccabe.max-complexity=1'`):** `reservar = 13`, `cancelar = 5`, `crear_tablas = 3`, `historial = 2` (`__init__ = 1`).
- **Pruebas posibles hoy en `cancelar` sin controlar el reloj y umbral de `V(G)` propuesto para código nuevo:** Sin poder controlar el reloj, solo se pueden escribir 2 pruebas deterministas para cancelar: cancelar una cita cuyo ID no existe (404) y cancelar una cita que ya estaba cancelada. Para código nuevo propongo un umbral de $V(G) <7 , ya que obliga a dividir funciones largas en unidades con una sola responsabilidad, facilita la lectura y permite cubrir todos los caminos posibles con pocos tests.

#### C.3 — Hotspots y *bus factor* (evidencia `E5`)

| Archivo | Cambios (commits) | Suma de V(G) de sus funciones | Cambios × V(G) |
|---|---:|---:|---:|
| `src/citas_api/servicio_citas.py` | 10 | 24 *(1 + 3 + 13 + 5 + 2)* | 240 |
| `src/citas_api/main.py` | 3 | 5 *(5 rutas × 1)* | 15 |

- **Autores en `servicio_citas.py`:** Marta Ruiz (`8` commits, `80 %`) y Óscar Lema (`2` commits, `20 %`).
- **Commits iniciales con Conventional Commits:** `4` de `15` (`chore:`, `feat(dominio):`, `docs:`, `fix:`).
- **Interpretación (*hotspot* y *bus factor*):** El hotspot claro del repositorio es src/citas_api/servicio_citas.py, con un índice de 240 frente a 15 de main.py (16 veces mayor), al concentrar tanto el mayor número de modificaciones como casi toda la complejidad ciclomática. Además, el 80 % de sus commits son de una sola persona, lo que deja un bus factor = 1: si no está disponible, el equipo pierde el conocimiento del sistema. Por último, solo 4 de 15 commits siguen Conventional Commits, lo que dificulta entender el historial de cambios y automatizar tareas.

#### C.4 — Ratio de deuda técnica

- Datos de `E4`: $L = 431$ líneas, $D = 36\text{ min}$, $c = 30\text{ min/línea}$.
- Coste de desarrollo estimado: $30 \times 431 = 12\,930\text{ min}$.
- $\text{Ratio} = \dfrac{36}{12\,930} \approx 0{,}002784 = 0{,}28\,\% \approx 0{,}3\,\% \Rightarrow$ **Calificación A** ($\le 5\,\%$), coincide con `sqale_debt_ratio = 0.3` de SonarQube.
- **Interpretación (paso 6):** La calificación A no refleja el miedo real del equipo a modificar el código. El ratio diluye los 36 minutos de deuda entre las 431 líneas totales y solo evalúa problemas locales de mantenibilidad, pero no captura los riesgos críticos vistos en C.2 y C.3: el fuerte acoplamiento a infraestructura externa (3 flechas rojas), la alta complejidad de reservar, la concentración del conocimiento en una sola persona (bus factor = 1) y la falta de pruebas automatizadas que protejan frente a regresiones.

#### C.5 — Vulnerabilidad en `historial` y borrador de *Security Advisory*

- **Severidad asignada, plazo del plan de ReservaSalud y detección en SonarQube Cloud:** Asigno una severidad Alta, ya que el endpoint historial permite consultar citas y datos privados de cualquier paciente sin autenticación. Según el plan de ReservaSalud, esto exige un plazo máximo de resolución de 7 días para severidad alta. En C.1, SonarQube Cloud la detectó. Mensaje: SQL Injection via HTTP request in ServicioCitas.historial().


## Sesión 2 (Partes D a F)

### Parte D — Plan de ACS v0.1 y ADR-0001
- Plan redactado en `docs/quality/PLAN-ACS.md` (v0.1, requisitos `RC-1` a `RC-5`, gates `G0–G6` y riesgos) y decisión de refactorización en `docs/adr/0001-arquitectura-hexagonal.md` ([PR #9](https://github.com/AntonioMPSpain/reservasalud/pull/9)).

### Parte E — Pruebas de caracterización y corrección de la inyección SQL
- Suite de caracterización en `tests/caracterizacion/` ([PR #11](https://github.com/AntonioMPSpain/reservasalud/pull/11), evidencia `E6`). El comportamiento actual ante solapamiento de cardiología (`10:00` y `10:15` asignadas a la misma profesional) se fijó como caracterización y se abrió un Issue aparte sin corregirlo todavía.

#### Partición de equivalencia y valores límite del horario (Paso E.3)

| Clase de equivalencia de la hora de inicio | ¿Válida o no válida? | Representante elegido |
|---|---|---|
| Antes de la apertura | No válida (`422`) | `07:45` |
| Dentro del horario, en múltiplos de 15 minutos | Válida (`201`) | `08:15` / `10:00` |
| Después del último inicio permitido | No válida (`422`) | `19:45` |
| Minuto que no es múltiplo de 15 | No válida (`422`) | `10:10` |
| Sábado o domingo | No válida (`422`) | Sábado `10:00` |

| Límite | Valor justo debajo | Valor en el límite | Valor justo encima |
|---|---|---|---|
| Apertura (`08:00`, paso 15 min) | `07:45` (`422`) | `08:00` (`201`) | `08:15` (`201`) |
| Último inicio (`19:30`, paso 15 min) | `19:15` (`201`) | `19:30` (`201`) | `19:45` (`422`) |

- **Pregunta incómoda (cardiología a las `19:30`):** La API la acepta con 201 porque solo comprueba que la hora de inicio no pase de 19:30, sin verificar cuándo acaba; como cardiología dura 45 minutos, la cita termina a las 20:15.
- **Regla de las 24 horas en `cancelar` (Paso E.4):** Hoy no se puede probar de forma determinista porque cancelar llama directamente a datetime.now(), lo que hace que el resultado dependa de la hora real del sistema.
- **Corrección de la inyección SQL (Paso E.5):** prueba en rojo (`E7a`), consulta parametrizada con `:t` y verificación en verde (`E7b` y `E6`) 

### Parte F — Revisión estructural, auditoría IA y revisiones (Paso F.4)
- Revisión SOLID propia y auditoría de 8 comentarios de la revisión de la IA (`E8_revision-ia.md`) documentadas en `docs/revision-estructural.md` ([PR #15](https://github.com/AntonioMPSpain/reservasalud/pull/15)).
- **Resumen de la comparación de revisiones (Paso F.3):**Ambas revisiones coincidieron en los problemas principales de SOLID y DRY, aunque la IA añadió detalles técnicos

## Sesión 3 (Partes G y H)

### Parte G — Refactorización a puertos y adaptadores y pruebas unitarias con dobles
- Refactorización por pasos (`G.2` a `G.6`) y retirada de `servicio_citas.py` manteniendo las 31 pruebas de caracterización en verde ([PR #17](https://github.com/AntonioMPSpain/reservasalud/pull/17), evidencia `E9`).
- **Puertos y reloj (Paso G.2):** Las 3 flechas rojas del mapa de la Parte B pasaron a ser puertos: PostgreSQL en RepositorioCitas, SMTP/Mailpit en Notificador y el reloj del sistema en Reloj
#### Medición de tiempos y coste de la pirámide (Paso G.8, evidencias `E10a` y `E10b`)
- **Valores medidos (media de 5 ejecuciones, [PR #19](https://github.com/AntonioMPSpain/reservasalud/pull/19)):**
  - Caracterización (`31` pruebas): media `10,411 s` → $t_c = 335{,}8\text{ ms/prueba}$.
  - Unitarias sin Docker (`17` pruebas): media `0,284 s` → $t_u = 16{,}7\text{ ms/prueba}$ (`E10b`: `17 passed` con `docker ps` vacío).
- **Cálculo para $N = 400$ pruebas ($f = 0{,}9$):**
  - $T_{\text{todas}} = 400 \times 335{,}8\text{ ms} = 134\,320\text{ ms} = \mathbf{134{,}32\text{ s}}$.
  - $T_{\text{pirámide}} = 0{,}9 \times 400 \times 16{,}7\text{ ms} + 0{,}1 \times 400 \times 335{,}8\text{ ms} = 6\,012 + 13\,432 = 19\,444\text{ ms} = \mathbf{19{,}44\text{ s}}$.
  - Cociente: $134{,}32 / 19{,}444 \approx \mathbf{6{,}91}$ veces más rápida (comprobación: $1 < 6{,}91 < 335{,}8 / 16{,}7 \approx 20{,}11$).
- **Interpretación (`RC-3` y determinismo de la regla de 24 h):** Se cumple ampliamente RC-3: la suite unitaria sin Docker tarda 0,284 s de media (muy por debajo del límite de < 5 s). Además, la regla de cancelación de 24 h es ya 100 % determinista, permitiendo probar sin fallos los valores límite exactos (24h01m, 24h00m y 23h59m).

### Parte H — La arquitectura como prueba (`import-linter` y `ADR-0002`)
- Tres contratos de arquitectura añadidos en `pyproject.toml`, prueba de fuego en rojo (`E11a`) y verde (`E11b`), y `docs/adr/0002-arquitectura-como-prueba.md` ([PR #21](https://github.com/AntonioMPSpain/reservasalud/pull/21)).
- **Dependencias transitivas (Paso H.2):** Al importar smtplib y sqlalchemy únicamente en dominio/modelos.py, también se rompió el contrato de aplicacion/ porque los casos de uso importan el dominio y heredan esas dependencias. Esto demuestra que import-linter analiza el grafo completo y detecta acoplamientos transitivos .
## Sesión 4 (Partes I y J)