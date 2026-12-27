# ADR-0001: Refactorizar citas-api a arquitectura hexagonal (puertos y adaptadores)

- **Estado:** aceptada
- **Fecha:** 27/12/2026
- **Decisores:** Responsable de calidad de citas-api (E006) y Revisor asignado

## Contexto
En la Parte C (evidencias 'E4' y 'E5') vimos que 'src/citas_api/servicio_citas.py' es el punto más frágil del proyecto: 'reservar' tiene una complejidad de 'V(G) = 13', el archivo es el hotspot principal ('240' frente a '15' en 'main.py') y tiene 'bus factor = 1' ('80 %' de cambios de una sola persona). Además, acopla directamente 3 dependencias externas, lo que impide hacer pruebas unitarias rápidas y deterministas sin arrancar Docker.

## Opciones consideradas
1. **Arquitectura hexagonal:** definir puertos con 'Protocol' e inyectar los adaptadores desde la raíz.
2. **Capas clásicas sin inversión de dependencias:** separar en módulos, pero manteniendo las llamadas directas a base de datos, correo y reloj.
3. **No refactorizar:** dejar el código igual y probar solo de extremo a extremo levantando Docker.

## Decisión
Elejo la opción 1 porque es la única que desacopla el dominio de PostgreSQL, SMTP y el reloj.

## Consecuencias
- **Positivas:** dominio aislado y testeable con dobles sin Docker, pruebas deterministas para la regla de las 24 h usando 'RelojFijo', y fronteras comprobables automáticamente con 'import-linter'.
- **Negativas:** más archivos y carpetas, algo más de indirección al leer el código y tener que mantener sincronizados los puertos con sus adaptadores y dobles.