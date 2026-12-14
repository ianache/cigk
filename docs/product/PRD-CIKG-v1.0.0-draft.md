# PRD — Code Intelligence & Knowledge Gateway (CIKG)

**Versión:** 1.0.0-draft | **Fecha:** 2026-12-13 | **Estado:** pendiente de aprobación

Repositorio objetivo: `ianache/cigk`. Organización: COMSATEL.

## 1. Visión y problema
Los agentes necesitan evidencia reproducible del código y conocimiento curado para evaluar cambios. Los repositorios, ramas y KB independientes dificultan la navegación y el análisis de impacto. CIKG procesa eventos MR/PR y expone contexto estructural y, progresivamente, semántico por MCP. No sustituye la KB ni el sistema de CI/CD.

## 2. Objetivos y usuarios
- Arquitectos, developers, QA, analistas funcionales, responsables de seguridad y agentes especializados: consultar cambios, restricciones y evidencias.
- Administradores: registrar productos, componentes, repositorios, políticas y dependencias.
- Revisores: evaluar impacto multiproducto y, posteriormente, aplicar gates auditables.
- Principio: Parse Once, Contextualize Many. Indexación por revisión del componente, contextualización por producto, decisión por MR/PR.

## 3. Decisiones y alcance
Confirmado: seis lenguajes (Java, Python, JavaScript, TypeScript, Kotlin, Dart); repositorios y ramas múltiples; disparo por MR/PR; componentes compartidos N:M con despliegue único por ambiente; KB organizacional común en Git y KB por producto; SQLite para MVP y MySQL 8.4 objetivo. Propuesto: Python 3.12+, FastAPI, SQLAlchemy 2, Alembic, Tree-sitter, MCP SDK; arquitectura modular sin broker externo obligatorio. Tree-sitter produce CST; el AST normalizado no implica resolución semántica. SCIP y LSP son enriquecimientos posteriores. No se promete paridad semántica entre lenguajes.

## 4. Arquitectura
```mermaid
flowchart TD
 G[GitLab MR / GitHub PR] --> W[Webhook y políticas de ramas]
 W --> J[Cola durable y workers]
 J --> C[Code Intelligence Engine]
 J --> R[Component Registry e Impact Resolver]
 K[KB organizacional y KB de productos] --> X[Knowledge Context Engine]
 C --> S[SQLite / MySQL 8.4]
 R --> S
 X --> S
 S --> M[MCP Gateway]
 M --> A[Agentes SDLC]
 A --> P[Policy Engine y revisión humana]
```
El repositorio de conocimiento sigue siendo fuente de verdad; la BD almacena metadatos, referencias y artefactos técnicos. No se crean tipos documentales OKF nuevos. Los agentes no modifican código ni KB por defecto.

## 5. Requisitos funcionales
| ID | Requisito | MVP | Criterio de aceptación |
|---|---|---|---|
| RF01 | Catálogo productos, componentes, repositorios N:M | 1 | Un componente se asocia a dos o más productos sin duplicar código |
| RF02 | Políticas por proveedor, repositorio y rama destino | 1 | Evento fuera de política queda registrado como ignorado |
| RF03 | Webhooks GitLab y GitHub autenticados | 1 | Apertura, actualización y reapertura disparan trabajos; cierre cancela vigencia |
| RF04 | Resolución de revisiones | 1 | Persistir SHA origen, destino, merge-base y candidato si disponible; conflictos explícitos |
| RF05 | Parsing de seis lenguajes | 1 | Fixtures válidos e inválidos por lenguaje; errores visibles, no éxito falso |
| RF06 | Persistencia incremental | 1 | Contenido idéntico reutiliza artefacto compatible; altas, bajas y renombres reflejados |
| RF07 | Diff estructural | 1 | Detectar símbolos añadidos, eliminados y modificados con ubicaciones |
| RF08 | Dependencias declarativas | 1 | Consultas inversas transitivas con ciclos y rutas de evidencia |
| RF09 | Federación KB | 1 | Resolver KB organizacional y cada KB de producto a commits exactos y documentos autorizados |
| RF10 | Agent Context Snapshot (ACS) | 1 | Un análisis de código, múltiples contextos de producto, manifiesto inmutable |
| RF11 | MCP de consulta | 1 | Agente recupera subárboles, símbolos, cambios, código y conocimiento paginado |
| RF12 | Estado y auditoría | 1 | Consultar trabajos, errores, reintentos, vigencia y procedencia |
| RF13 | Descubrimiento estático de dependencias | 2 | Evidencias detectadas se reconcilian sin sobrescribir declaraciones |
| RF14 | SCIP/LSP bajo demanda | 2 | Capacidades por lenguaje explícitas; referencias semánticas trazables |
| RF15 | Evaluación paralela multiproducto | 2 | Resultado individual y consolidado; faltantes no equivalen a conformidad |
| RF16 | Políticas advisory | 2 | Recomendaciones sin bloquear merges |
| RF17 | Gates gobernados | 3 | PASS/REVIEW/BLOCK con política versionada, evidencias y autorización humana |
| RF18 | Integración portal y CI/CD | 3 | Gate vinculado a SHA exacto y resultado vigente |
| RF19 | Dependencias observadas runtime | 4 | Evidencias OpenTelemetry por ambiente y ventana temporal |
| RF20 | Migración MySQL 8.4 | 4 | Migración ensayada, integridad y equivalencia funcional verificadas |

## 6. Flujo de procesamiento
1. Autenticar webhook y persistir evento antes de confirmar recepción.
2. Evaluar política; deduplicar por proveedor, repositorio, evento y revisión.
3. Resolver origen, destino, merge-base y candidato de integración. Obtener código con credenciales de lectura; no ejecutar código no confiable.
4. Generar manifiesto de archivos y reutilizar árboles por hash, lenguaje, gramática, parser y esquema. Registrar errores y exclusiones.
5. Comparar merge-base/origen para cambios propuestos y destino/candidato para efecto de integración, si existe candidato.
6. Resolver componentes y productos mediante dependencias inversas; conservar rutas y cobertura desconocida.
7. Fijar commits de KB organizacional y KB de cada producto; recuperar conocimiento según permisos y estado permitido.
8. Publicar ACS y estado de capacidades. Exponer MCP. En MVP1 no ejecutar aprobaciones.
9. Ante nuevo SHA de origen o destino, marcar el contexto anterior obsoleto y reprocesar. Ante cambios relevantes de KB o política, invalidar evaluaciones y generar nuevo ACS. Reconciliar eventos perdidos periódicamente.

Estados del trabajo: RECEIVED, QUEUED, RUNNING, READY, PARTIAL, FAILED, SUPERSEDED, CANCELLED, IGNORED. READY exige capacidades obligatorias completas; PARTIAL no habilita gates.

## 7. Modelo de dominio y persistencia
- Catálogo: products, components, product_components, code_repositories, component_repositories, branch_policies.
- Despliegue: environments, component_deployments (componente + ambiente, SHA/version; sin product_id).
- Dependencias: component_dependencies, dependency_evidence (origen, tipo, revisión, ambiente, vigencia, validación).
- Conocimiento: knowledge_repositories, knowledge_snapshots, component_knowledge_bindings.
- Procesamiento: git_events, merge_requests, processing_jobs, code_snapshots, snapshot_files, syntax_artifacts, symbols, structural_changes, symbol_references.
- Contexto: agent_contexts, context_products, context_knowledge_snapshots.
- Gobierno: mr_analyses, product_impact_analyses, findings, gate_decisions, audit_events.

Un componente puede tener varios repositorios; un repositorio puede implementar varios componentes mediante rutas declaradas. Los árboles comprimidos se almacenan como BLOB en la BD única; los símbolos consultables se indexan aparte. SQLite WAL con escritor coordinado y volumen persistente local; no compartir archivo WAL por red entre nodos. Adaptadores FTS5/FULLTEXT y pruebas de compatibilidad. Git workspaces temporales no constituyen una segunda BD. Retención y recolección de artefactos sin referencias configurables.

## 8. Dependencias e impacto
MVP1: catálogo declarativo y recorrido inverso mediante CTE recursiva o algoritmo equivalente con detección de ciclos. MVP2: detección estática REST/gRPC, Kafka/RabbitMQ, OpenAPI, dependencias de paquetes, configuración y datos. MVP4: evidencias runtime. Mantener evidencias DECLARED, DISCOVERED, OBSERVED independientes. Ausencia de tráfico no implica ausencia de dependencia. Diferenciar impacto directo, transitivo, potencial y desconocido. Un despliegue compartido exige evaluar todos los consumidores relevantes; no asumir versiones diferentes por producto. Los hallazgos estáticos no actualizan automáticamente la KB curada.

## 9. Agent Context Snapshot
Manifiesto técnico inmutable con context_id, MR/PR, proveedor, repositorio, componente, SHA origen/destino/base/candidato, versión del parser, índice y diff, revisión de catálogo y política, KB organizacional por SHA, contextos por producto y SHA de KB, rutas de impacto, capacidades, cobertura, errores y fecha. Los identificadores de contexto no otorgan permisos. Las consultas de conocimiento deben respetar revisión fijada, no recuperar silenciosamente HEAD. Si KB-COMSATEL no admite consultas por SHA, implementar adaptador de checkout inmutable o marcar capacidad incompleta.

## 10. Contratos MCP
Herramientas MVP1: list_repositories, list_branches, get_component, get_component_consumers, get_mr_context, get_changed_files, get_ast, query_ast, get_changed_symbols, get_structural_diff, get_symbol_source, resolve_affected_products, get_product_impact_context, get_product_knowledge, get_shared_knowledge, get_processing_status. MVP2: find_symbol_references, get_call_hierarchy, get_cross_product_impact.
Entradas: context_id, producto autorizado, filtros, cursor y límites. Salidas: datos, procedencia (repositorio, SHA, ruta, rango), capability_status, cobertura y paginación. Errores tipados: NOT_FOUND, FORBIDDEN, STALE_CONTEXT, CAPABILITY_UNAVAILABLE, PARTIAL_RESULT. Limitar tamaño y complejidad de consultas; no exponer filesystem arbitrario.

## 11. Políticas y gobierno
Estados de evaluación: COMPLIANT, NON_COMPLIANT, INDETERMINATE, NOT_APPLICABLE. El agente emite evidencia, no aprueba directamente. MVP2 advisory. MVP3 motor determinista de políticas versionadas: BLOCK ante incumplimiento objetivo bloqueante confirmado; REVIEW ante riesgo alto, incertidumbre, contexto obsoleto o evidencia incompleta; PASS solo con verificaciones obligatorias completas, vigentes y riesgo permitido. No usar confianza del LLM como única evidencia. Excepciones humanas con identidad, justificación, caducidad y SHA. Reglas por rama destino; develop evaluación temprana, certification/release/main mayor rigor. Umbrales y políticas definitivas requieren aprobación. PASS de CIKG no equivale a merge automático ni sustituye otros checks.

## 12. Requisitos no funcionales y seguridad
- Autenticación de webhook según proveedor (firma GitHub, token GitLab), TLS, secretos fuera de BD y logs; protección de replay y límites de payload.
- RBAC por repositorio y producto, autorización conjunta código/KB, auditoría de consultas y decisiones. Aislamiento de workspaces y workers; impedir traversal, symlinks fuera del workspace y ejecución de hooks/builds no confiables.
- Tratar código y KB como datos no confiables ante prompt injection; no ejecutar instrucciones contenidas en ellos. Sin envío externo de código sin autorización.
- Cola durable en BD, leases, reintentos acotados, recuperación tras reinicio, idempotencia, métricas y logs estructurados.
- Objetivos preliminares para benchmark: ACK webhook p95 <= 2 s tras persistencia; consultas de símbolos p95 <= 500 ms con 100k símbolos; análisis incremental p95 <= 60 s para 50 archivos y hasta 1 MiB modificado, excluyendo red y enriquecimiento semántico. Medir en CPU 8 vCPU/16 GB propuesta; no son resultados verificados.
- Backup y restauración probados; política de retención, RPO/RTO y cuotas pendientes de aprobación.

## 13. Roadmap y entregables
MVP1: servicio modular, SQLite, fixtures de seis lenguajes, catálogo N:M, webhooks, parsing incremental, diff, impacto declarativo, ACS, MCP, documentación y pruebas reproducibles. MVP2: descubrimiento estático, SCIP/LSP, agentes paralelos, advisory. MVP3: políticas, portal, gates y auditoría. MVP4: runtime, MySQL, calibración. No incluir Neo4j, Kafka, Redis o MinIO como requisitos obligatorios del MVP.

## 14. Pruebas de aceptación end-to-end
- Registrar componente compartido por dos productos con KB organizacional y dos KB específicas; recibir MR válido y obtener un único conjunto de artefactos de código y dos contextos independientes.
- Repetir webhook: no duplicar trabajo ni artefactos. Cambiar SHA: contexto anterior obsoleto. Cambiar destino o KB: reevaluación conforme política.
- Dependencia transitiva con ciclo: terminar sin duplicados y mostrar ruta de impacto.
- Probar los seis lenguajes, errores de parsing, renombres, eliminaciones y reutilización de contenido.
- Consultar por MCP un subárbol y evidencia de KB con SHA exacto; denegar producto no autorizado.
- Reiniciar worker durante procesamiento: recuperar trabajo sin pérdida. Probar webhook inválido, path traversal y contenido con instrucciones maliciosas.
- MVP2/3: una incompatibilidad confirmada en un producto impide PASS según política; evidencia incompleta requiere REVIEW; resultados obsoletos nunca habilitan gate.

## 15. Métricas de éxito
Cobertura de parsing por lenguaje; porcentaje de artefactos reutilizados; latencia por etapa; eventos perdidos/duplicados; cobertura de dependencias; porcentaje de ACS completos; precisión de hallazgos contrastada por revisores; falsos positivos/negativos; tiempo de revisión humana. Establecer baseline antes de enforcement.

## 16. Riesgos y decisiones pendientes
Validar gramáticas Kotlin/Dart y cobertura real; disponibilidad de MCP KB por SHA; inventario de componentes y consumidores; compatibilidad GitLab on-prem y GitHub; permisos y credenciales; límites de almacenamiento y retención; criterios de gate; despliegue y carga objetivo. Las metas de rendimiento son hipótesis. El modelo de políticas, stack y roadmap son propuestas, no aprobaciones implícitas. No se ha implementado ni probado software en esta fase.

## 17. ADRs propuestos
ADR-001 eventos Git; ADR-002 relación producto-componente N:M; ADR-003 snapshots inmutables; ADR-004 Parse Once Contextualize Many; ADR-005 KB federada; ADR-006 despliegue compartido; ADR-007 dependencias híbridas; ADR-008 MCP; ADR-009 evaluación paralela; ADR-010 políticas de riesgo; ADR-011 SQLite a MySQL; ADR-012 aislamiento y seguridad.

## 18. Definition of Done del MVP1
Todos los RF de MVP1 y pruebas aplicables superados con evidencia reproducible; instalación documentada; migraciones SQLite; catálogo de capacidades por lenguaje; demo MR a MCP con dos productos; revisión de seguridad y aprobación humana del alcance. No declarar completado si hay capacidades obligatorias parciales.
