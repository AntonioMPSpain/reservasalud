# Plan de ACS · ReservaSalud · v0.1 
Versión | Fecha | Autor | Cambios |
0.0
0.1 | 27/12/2026 | @AntonioMPSpain | 
## 1. Propósito, alcance y contexto  ·  Lab 2

'citas-api' es el servicio de ReservaSalud que gestiona las reservas, cancelaciones e historial de citas médicas para clínicas privadas. Este plan fija los mínimos de calidad y seguridad para evolucionar la v0.9 sin romper nada.

**Línea base medida (v0.9, evidencias E4 y E5):**
- Tamaño y mantenibilidad (SonarQube Cloud): 
    · 431 LOC
    · Deuda técnica 36 min, 
    · Ratio 0.3 % 
    · 25 maintainability issues
    · 0.0 % duplicación.
- Seguridad: '7' security issues (incluyendo inyección SQL 'pythonsecurity:S3649' Blocker en 'ServicioCitas.historial'), '0' security hotspots.
- Complejidad y estructura: 'V(G)' máxima = '13' en 'reservar', hotspot en 'src/citas_api/servicio_citas.py' ('10' commits × '24' = '240' frente a '15' en 'main.py'), 'bus factor = 1' ('80 %' de cambios de un usuario), '0' pruebas unitarias y '3' dependencias externas acopladas (PostgreSQL, SMTP, reloj).

**Requisitos de calidad medibles (ISO/IEC 25010:2023 · enfoque GQM):**

| ID | Característica · subcaracterística | Requisito medible | Cómo se mide (evidencia) |
|---|---|---|---|
| RC-1 | Seguridad · Confidencialidad | 0 vulnerabilidades altas o críticas abiertas más allá del plazo de §8 | Semgrep y Trivy en G1, SonarQube Cloud en G2 |
| RC-2 | Mantenibilidad · Modularidad | 0 contratos de arquitectura rotos en 'main' | 'import-linter' en G0 y G1 |
| RC-3 | Mantenibilidad · Capacidad para ser probado (*Testability*) | Suite unitaria sin Docker en '< 5 s' y cobertura código nuevo '≥ 80 %' | 'pytest -m "not caracterizacion"', SonarQube Cloud G2 |
| RC-4 | Mantenibilidad · Analizabilidad / Complejidad | 'V(G) <= 6' en funciones nuevas y ratio de deuda '≤ 5 %' | Ruff 'C901', SonarQube Cloud G2 |
| RC-5 | Fiabilidad · Disponibilidad / Eficiencia | SLO de «Reservar cita»: disponibilidad '≥ 99,5 %' y latencia 'p95 < 500 ms' | Métricas y SLO en Lab 5 |

## 2. Marco normativo  ·  Lab 2
- **RGPD:** Al ser categoría especial, nunca se usan datos reales de pacientes en pruebas, logs ni IA.
- **CRA / NIS2:** Exige gestionar vulnerabilidades en plazo, controlar dependencias (SBOM) y proteger la cadena de suministro.
- AI Act: Sugerencia de huecos se clasifica como riesgo mínimo


## 3. Organización y roles  ·  Lab 2
| Actividad / Decisión | Autor ('E006' / '@AntonioMPSpain') | Revisor ('@antoniompucam') | Tech Lead (Richard Avilés López) 
|---|---|---|---|
| Implementación, pruebas y apertura de PR | R | I | I |
| Revisión de PR y aprobación G3 (`CODEOWNERS`) | C | R/A | I |
| Cambios en el Plan de ACS y ADR | R | C | A |
| Excepciones (*break-glass*) a un gate | C | C | A |

En RACI, **R** ejecuta, **A** aprueba, **C** es consultado e **I** es informado; `CODEOWNERS` asigna automáticamente al revisor obligatorio en cada PR (G3).

## 4

## 5. Estándares y Definition of Done  ·  Lab 2
Un PR está terminado cuando cumple:
- Commits en formato *Conventional Commits* y sin `force-push`.
- Issue enlazado y plantilla del PR rellena.
- Uso de IA declarado en `docs/lab2-ia.md`.
- Sin secretos ni datos reales de pacientes.

## 6. Estrategia de pruebas  ·  Lab 2 (inicio) y Lab 3
Seguiremos una pirámide de pruebas: base amplia de unitarias rápidas con dobles sin Docker, nivel medio con pruebas de caracterización e integración.

## 7. Quality Gates  ·  Lab 2 (G0–G3)
| Gate | Criterio | Umbral | Acción | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| G0 | Estilo, secretos y arquitectura en local (`pre-commit`) | 0 errores Ruff, 0 secretos Gitleaks, 0 contratos rotos | `hard` (bloquea commit) | Autor | Salida `pre-commit` / `.pre-commit-config.yaml` | En implantación  |
| G1 | Build, pruebas, SAST (Semgrep + regla propia) y SCA (Trivy) | 100 % tests en verde, 0 errores Semgrep, 0 CVE altas/críticas corregibles | `hard` (bloquea PR) | Pipeline CI / Autor | GitHub Actions `.github/workflows/calidad.yml` | En implantación |
| G2 | Calidad de código nuevo («Clean as You Code») | Quality Gate «Sonar way» (0 issues nuevos, hotspots revisados, ≥ 80 % cobertura nuevo, ≤ 3 % duplicación) | `hard` (bloquea PR) | Pipeline CI / Autor | SonarQube Cloud (`sonar-project.properties`) | En implantación|
| G3 | Revisión por pares y propietarios | ≥ 1 aprobación de `CODEOWNERS` y conversaciones resueltas | `hard` (bloquea fusión) | Revisor (`CODEOWNERS`) | Ruleset `main protegida` y PR | En implantación 

## 9

## 8. Seguridad y cadena de suministro  ·  Lab 2 
- **Plazos máximos de corrección:** Crítica (`48 h`), Alta (`7 días`), Media (`30 días`), Baja (`próximo ciclo`).
- **Controles:** Gitleaks en G0, Semgrep (con regla propia CWE-89) y Trivy en G1, SonarQube en G2, Dependabot.

## 10

## 11

## 12. Métricas e informes  ·  Lab 2
| Métrica | Línea base (v0.9) | Objetivo / Actual (v1.0.0) | Fuente |
|---|---|---|---|
| Lines of Code (LOC) | `431` | | SonarQube Cloud |
| Technical Debt / Ratio | `36 min` (`0.3 %`, A) |  | SonarQube Cloud |
| Vulnerabilidades (Security issues) | `7` (1 Blocker SQLi) |  | SonarQube Cloud / Trivy |
| Complejidad máxima `V(G)` | `13` (`reservar`) |  | Ruff (`C901`) |
| Pruebas automáticas (caracterización / unitarias) | `1` ejemplo / `0` unitarias |  | `pytest` |
| Contratos de arquitectura rotos | N/A (sin contratos) |  | `import-linter` |

## 13. Riesgos  ·  Lab 2
| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| Pérdida de conocimiento por `bus factor = 1` (80 % de cambios en `servicio_citas.py` por una persona) | Alta | Alto | Revisiones G3, ADR, refactorización modular y pruebas. |
| Regresiones al refactorizar código heredado sin pruebas | Alta | Alto | Crear pruebas de caracterización antes de refactorizar. |
| Fuga de datos de salud (RGPD) por SQLi o dependencias vulnerables | Media | Crítico | Parametrizar SQL y mantener activos Gitleaks, Semgrep y Trivy. |

## 14. Mejora continua y revisión  ·  Lab 2
El plan se revisa en cada laboratorio y nueva versión del servicio. Los cambios se hacen por PR aprobado por el revisor o el Tech Lead, quedando el historial en Git y en la tabla de versiones.