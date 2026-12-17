# Qué se toma de REA para la evidencia y los desconocidos

Corrida del 2026-12-17 sobre `tests/fixtures/blog_frontend`. REA se usó una vez para ver su salida; specIR no depende
de ella. Un campo se toma si sirve para una de tres cosas: citar la evidencia desde más de un hecho (**citar**), saber de
dónde salió (**origen**) o cerrar un desconocido (**cerrar**).

## Los dos ejemplos

- **Evidencia** `ev_ff746bea…`: `analyze_javascript_application` con `input_path` = el fixture, `format: directory`,
  `detail: summary`. Encontró 5 archivos, 201 nodos y ningún error de lectura. No sacó relaciones de la familia `request`.
- **Desconocido** `unk_6d359522…`: `record_unknown` con la pregunta "Which API operation does the Publish button call,
  with which HTTP method and route?", `severity: medium`, `domain: interface`, `required_authority: shipped-artifact`,
  `required_confidence: derived`, y la evidencia anterior como apoyo. El caso es real: el botón llama a `client.POST` de
  `openapi-fetch`, y REA solo cubre `fetch`, `WebSocket` y `node:http`. specIR sí lo extrae.

## Evidencia

| Campo | Qué es | Correspondencia | Se toma |
|---|---|---|---|
| `evidence_id` | identidad, calculada del contenido | el término de `prov/Entity` | sí, citar |
| `subject` (`name`, `digest`, `format`, `architecture`, `local_path`) | lo observado y su huella | `prov/hadPrimarySource` hacia un ancla `(at "ruta")`; kimun calcula la huella | sí, origen: solo el ancla |
| `provider` (`id`, `name`, `version`) | qué herramienta la produjo | `prov/wasAttributedTo` | sí, origen |
| `operation` | qué se corrió | `prov/wasGeneratedBy` | sí, origen |
| `parameters` | con qué argumentos | `prov/used` en esa actividad | sí, origen: permite repetirla |
| `evidence_links` | la evidencia de la que nace | `prov/wasDerivedFrom` | sí, origen |
| `locations` | en qué parte del artefacto | la misma ancla de `subject` | no: repetido |
| `confidence` | `observed`, `derived` o `inferred` | `origen` de specIR, que ya tiene las tres | sí, cerrar: con el término de specIR |
| `authority` | de qué tipo de fuente viene | sin correspondencia | sí, cerrar: una prueba que corrió vale distinto que leer el código |
| `limitations` | qué no cubre lo observado | sin correspondencia | sí, cerrar: evita dar por ausente lo que no se miró |
| `environment` | dónde se ejecutó | `prov/atLocation` | no por ahora: vacío en un análisis estático |
| `normalized_result`, `raw_result` | el resultado completo | sin correspondencia | no: copia lo observado; queda en su archivo |
| `predicate_type`, `analysis_profile` | formato interno de REA | sin correspondencia | no |

## Desconocido

| Campo | Qué es | Correspondencia | Se toma |
|---|---|---|---|
| `unknown_id` | identidad | el término de `prov/Entity` | sí, citar |
| `question` | lo que no se sabe | `rdfs/comment` | sí, cerrar |
| `status` | `open`, `investigating`, `blocked`, `contradicted`, `resolved` | SKOS, `unknown-status` | sí, cerrar: solo abierto y resuelto |
| `resolution` (`disposition`, `rationale`, `evidence_ids`) | cómo se cerró | `resolved-by` hacia la evidencia | sí, cerrar: solo la evidencia |
| `supporting_evidence_ids` | lo que se sabe hasta ahora | `prov/wasDerivedFrom` | sí, origen |
| `contradicting_evidence_ids` | lo que se opone | sin correspondencia | no por ahora |
| `required_authority`, `required_confidence` | qué evidencia bastaría para cerrarlo | sin correspondencia | no por ahora: lo exige la forma de verificarse de la clase |
| `required_environment`, `recommended_probes` | cómo averiguarlo | sin correspondencia | no: es trabajo, va en una tarea de deskops |
| `severity`, `domain` | prioridad y área | sin correspondencia | no: es trabajo |
| `relationships` | dependencias entre desconocidos | sin correspondencia | no |
| `revision`, `previous_revision_digest`, `revision_digest`, `mutation_evidence_ids`, `scope_digest` | historia de cambios | la lleva kimun (`:replaces`, `:by`, `:at`) | no: repetido |

REA no dice a qué elemento se refiere un desconocido. specIR sí lo necesita: es `unknown-about`.
