# ADR-0002: Verificar las fronteras de la arquitectura hexagonal 

- **Estado:** aceptada
- **Fecha:** 2026-12-29
- **Decisores:** Responsable de calidad (E006) y Revisor asignado (antoniompucam)

## Contexto
Tras migrar `citas-api` a arquitectura hexagonal (ADR-0001), dejar las reglas de capas solo documentadas no impide que en un cambio futuro alguien importe infraestructura (`sqlalchemy`, `smtplib` o `fastapi`) desde el dominio o los casos de uso

## Opciones consideradas
1. **Contratos ejecutables con `import-linter`:** definir reglas declarativas de arquitectura en `pyproject.toml` y ejecutarlas automáticamente en `pre-commit` y en CI .
2. **Revisión manual en PRs:** confiar en que el revisor detecte imports prohibidos.
3. **Prueba propia con el módulo `ast` de Python:** escribir un script a medida que recorra los archivos y compruebe los import.

## Decisión
Elijo la opción 1 porque analiza el grafo completo de dependencias (detectando también *imports* transitivos), se configura de forma clara sin mantener código propio y se ejecuta en segundos tanto en local 

## Consecuencias
- **Positivas:** las fronteras de la arquitectura hexagonal se validan en cada commit y PR de forma automática, evitando la degradación del diseño con el tiempo.
- **Negativas (lo que aceptamos pagar):** añade una herramienta más a mantener en el entorno y existe el riesgo de que alguien añada excepciones `ignore_imports` para saltarse un fallo sin justificarlo.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** si aparecen excepciones `ignore_imports` en `pyproject.toml` sin un ADR que las justifique, o si algún contrato acaba desactivado para desbloquear un PR.