# Evaluación arquitectónica preliminar basada en ATAM

Referencia: CMU SEI, Architecture Tradeoff Analysis Method (ATAM), https://www.sei.cmu.edu/library/atam-method-for-architecture-evaluation/.

## Alcance y proceso
Preparación documental, no evaluación ATAM formal. Las nueve actividades son: presentar ATAM, presentar drivers de negocio, presentar arquitectura, identificar enfoques arquitectónicos, generar utility tree, analizar enfoques, brainstorm y priorizar escenarios con stakeholders, analizar enfoques nuevamente y presentar resultados. Se han preparado insumos para las primeras seis; las sesiones, priorización consensuada y resultados finales están pendientes.

## Drivers
Contexto reproducible para agentes; impacto multiproducto; seguridad; MVP ligero; evolución a MySQL; integración Git y KB. Arquitectura de referencia en PRD.

## Utility tree preliminar
Importancia/dificultad son hipótesis H (alta), M (media). Cada escenario reside en un ASR independiente.

| Atributo | Escenario | Importancia | Dificultad | Decisión |
|---|---|---|---|---|
| Fiabilidad | [ASR-001](asr/ASR-001.md) | H | H | [ADR-001](adr/ADR-001.md) |
| Modificabilidad | [ASR-002](asr/ASR-002.md) | H | M | [ADR-002](adr/ADR-002.md) |
| Integridad | [ASR-003](asr/ASR-003.md) | H | M | [ADR-003](adr/ADR-003.md) |
| Rendimiento | [ASR-004](asr/ASR-004.md) | H | H | [ADR-004](adr/ADR-004.md) |
| Trazabilidad | [ASR-005](asr/ASR-005.md) | H | H | [ADR-005](adr/ADR-005.md) |
| Integridad de impacto | [ASR-006](asr/ASR-006.md) | H | M | [ADR-006](adr/ADR-006.md) |
| Analizabilidad | [ASR-007](asr/ASR-007.md) | H | H | [ADR-007](adr/ADR-007.md) |
| Interoperabilidad | [ASR-008](asr/ASR-008.md) | H | M | [ADR-008](adr/ADR-008.md) |
| Escalabilidad | [ASR-009](asr/ASR-009.md) | H | H | [ADR-009](adr/ADR-009.md) |
| Seguridad de decisión | [ASR-010](asr/ASR-010.md) | H | H | [ADR-010](adr/ADR-010.md) |
| Portabilidad | [ASR-011](asr/ASR-011.md) | H | H | [ADR-011](adr/ADR-011.md) |
| Seguridad | [ASR-012](asr/ASR-012.md) | H | H | [ADR-012](adr/ADR-012.md) |

## Temas de riesgo
R1: integridad y vigencia de contexto (ASR-001/003/005/010). R2: cobertura de dependencias y parsing (004/006/007). R3: seguridad y aislamiento (008/012). R4: escalabilidad y persistencia (009/011). No-riesgos confirmados: ninguno. Los ADR registran sensibilidad, tradeoffs y pruebas propuestas.

## Taller y gate de aprobación
Convocar sponsor, arquitecto, Dev, QA, AF, seguridad e infraestructura; validar drivers y arquitectura; generar escenarios adicionales y votar importancia; analizar los escenarios prioritarios, registrar riesgos/no-riesgos y responsables; presentar resultados y actualizar ASR/ADR antes de aprobar. No confundir aprobación de PR con aceptación de cada decisión. Los archivos son documentos técnicos independientes; no se afirma conformidad STD-OKF sin validar su esquema vigente.
