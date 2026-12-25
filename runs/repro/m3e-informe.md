# Informe del ensayo M3e

Proyecto: /tmp/m3e-ensayo. Primero deskops (147 mudados, 15 no mudados, 101 de proceso), después specIR (--origen specir): 30 mudados, 12 no mudados (todos grupo otro), 0 de proceso, 17 dudosos.

Total mudados: 177 = 147 + 30, menos 0 choques de ids. declare read: ok.

Por clase specIR: Capability 11, Constraint 5, Decision 6, Guideline 5, Term 3.

# Informe de migrate.sh (deskops)

- deskops: `/home/jp/proyectos/SLDB_1/deskops` @ `a4270b2833c0361ea39b32fb9765156a2150d635`
- lista: `/home/jp/proyectos/SLDB_1/specir-m3e/desk/drawer/plans/modelo-coherente/m3-grupos.yaml`
- proyecto: `/tmp/m3e-ensayo`
- duracion: 800 s

## Mudados: 147

- Capability: 39
- Constraint: 21
- Decision: 13
- Guideline: 53
- Term: 21

## No mudados: 15

- `atom-auditoria-de-atomos-y-pills-con-las-tres-preguntas`: grupo 'no sé': la tabla no lo muda
- `atom-deskops-automates-repeated-workflow-obligations`: grupo 'otro': la tabla no lo muda
- `atom-deskops-still-reads-workflow-surfaces-as-files-where-it-could-compose-them`: grupo 'no sé': la tabla no lo muda
- `atom-docs-configuration-md-explica-que-es-configuracion-en-deskops-y-como-se-declara-un-tipo-de-tarea`: grupo 'no sé': la tabla no lo muda
- `atom-el-golden-de-help-de-deskops-drawer-refleja-la-descripcion-nueva-de-drawer-remove`: grupo 'otro': la tabla no lo muda
- `atom-el-snapshot-de-contratos-de-modelo-acepta-el-cambio-solo-de-descripcion-de-ruledoc`: grupo 'otro': la tabla no lo muda
- `atom-init-y-sus-tests-asumen-la-resolucion-por-nombre-de-enlaces-de-sldb-3`: grupo 'otro': la tabla no lo muda
- `atom-la-copia-empaquetada-de-la-faq-deskops-data-faq-md-es-identica-a-docs-faq-md`: grupo 'otro': la tabla no lo muda
- `atom-la-suite-de-deskops-en-un-solo-proceso-cabe-en-memorymax-2g-gracias-a-una-fixture-autouse-que-limpia`: grupo 'otro': la tabla no lo muda
- `atom-los-4-atomos-de-salud-del-desk-dejan-de-dar-ruido-estructural-en-sldb-stores-check`: grupo 'otro': la tabla no lo muda
- `atom-los-bloques-bash-runnable-del-manual-del-operador-se-ejecutan-en-orden-contra-el-cli-real`: grupo 'otro': la tabla no lo muda
- `atom-operations-py-es-una-fachada-y-cada-artefacto-declara-su-forma-en-su-modelo`: grupo 'otro': la tabla no lo muda
- `atom-se-borra-el-detector-legacy-de-related-atoms-y-los-alias-scaffold-desk-y-ensure-lifecycle-graph`: grupo 'otro': la tabla no lo muda
- `atom-se-borro-el-camino-legacy-de-deskops-message-sin-subcomando-es-un-error-de-uso`: grupo 'otro': la tabla no lo muda
- `atom-un-cambio-de-contrato-de-un-modelo-se-registra-a-propósito-en-el-snapshot-y-en-el-store`: grupo 'otro': la tabla no lo muda

## De proceso (quedan como pills en deskops): 101

- `atom-agents-read-by-decision-need`
- `atom-agents-read-through-semantic-tools`
- `atom-automatic-routines-vs-llm-tasks`
- `atom-available-tasks-are-board-routed-work`
- `atom-cada-ejecutor-de-dispatch-trabaja-en-su-propio-git-worktree-y-reap-integra-su-rama`
- `atom-cada-intento-de-dispatch-tiene-su-propio-rundoc-con-intencion-y-confirmacion-separadas`
- `atom-changes-flow-through-tasks-and-pills`
- `atom-cheap-zero-context-reviews-test-the-brief-recursively`
- `atom-clean-agents-start-from-minimum-workflow-set`
- `atom-clean-subagent-ambiguity-review`
- `atom-cli-gaps-become-tracked-work`
- `atom-cli-mutation-testing-uses-sandbox-desk-roots`
- `atom-closeout-evidence-is-declared-at-task-creation-and-verified-exactly`
- `atom-closeout-resolved-by-cierra-una-tarea-cuyo-trabajo-ya-entró-por-pr`
- `atom-closeout-validates-knowledge-surfaces`
- `atom-closeout-verify-cubre-los-archivos-bajo-un-directorio-target-sea-nodo-del-grafo-o-missing`
- `atom-closeout-verify-escribe-recibos-de-evidencia-como-reviewdoc-kind-evidence`
- `atom-closing-commits-are-tool-made-and-run-linked`
- `atom-code-changes-close-with-tests-and-commit`
- `atom-deskops-review-record-deja-recibos-reproduction-goldens-y-owner-sin-modelo`
- `atom-dispatch-commitea-el-run-md-del-run-dir-junto-con-su-rundoc`
- `atom-dispatch-commitea-los-rundoc-que-escribe`
- `atom-dispatch-start-no-falla-si-el-rundoc-de-la-identidad-ya-esta-trackeado`
- `atom-dispatch-start-sincroniza-el-template-de-scion-por-su-ruta`
- `atom-dispatch-start-solo-se-frena-por-la-memoria-de-la-maquina-o-porque-la-tarea-ya-tiene-agente`
- `atom-dispatch-start-tester-espera-a-que-la-rama-del-ejecutor-este-integrada`
- `atom-do-not-atomize-a-coherent-deliverable-into-disconnected-tasks`
- `atom-drawer-is-not-active-work`
- `atom-drawers-feed-tasks-through-promotion`
- `atom-el-board-declara-las-fases-del-dag`
- `atom-el-commit-de-cierre-stagea-solo-lo-que-escribio-el-cierre-en-sldb`
- `atom-el-gate-atom-materialization-del-closeout-acepta-un-atomo-declarado-por-la-tarea-que-cita-el-archivo`
- `atom-el-gate-de-tests-del-closeout-acepta-archivos-de-test-de-typescript`
- `atom-el-gate-de-tests-del-closeout-acepta-pruebas-de-node`
- `atom-el-gate-de-tests-del-closeout-acepta-py-bajo-cualquier-tests-del-repo-o-declarados-en-files`
- `atom-el-reap-encola-el-tester-tras-integrar-un-ejecutor`
- `atom-en-modo-pr-la-rama-task-id-vive-en-su-propio-worktree-y-el-checkout-principal-nunca-cambia-de-rama`
- `atom-every-change-needs-descriptive-commit`
- `atom-first-safe-action-follows-read-route`
- `atom-inbox-is-coordination-intake`
- `atom-inbox-routes-external-needs-toward-work`
- `atom-integrate-corre-la-suite-con-basetemp-propio-y-limpia-temporales-de-corridas-muertas`
- `atom-integrate-en-modo-pr-termina-en-un-pr-hacia-la-rama-base-declarada`
- `atom-integrate-extiende-el-tip-a-head-cuando-despues-del-closeout-solo-hay-commits-de-desk`
- `atom-integrate-extiende-el-tip-sobre-un-merge-de-la-rama-remota`
- `atom-integrate-no-empuja-por-separado-un-commit-de-codigo-que-no-avanza-rapido-sobre-el-remoto`
- `atom-integrate-saltea-el-push-del-sha-de-codigo-cuando-ya-es-ancestro-de-origin`
- `atom-la-consistencia-del-ciclo-de-vida-de-una-tarea-es-un-validador-de-taskdoc`
- `atom-la-guia-versionada-de-deskops-dice-que-los-cambios-solo-de-desk-van-en-el-checkout-principal`
- `atom-la-limpieza-de-pytest-of-scion-en-dispatch-reap-se-redirige-por-entorno-y-los-tests-del-cli-no-tocan`
- `atom-large-worktree-changes-need-explanatory-slices`
- `atom-las-transiciones-del-ciclo-de-vida-de-una-tarea-son-aristas-con-efectos-declarados`
- `atom-los-agentes-despachados-corren-pytest-con-basetemp-en-tmp-del-contenedor-y-reap-limpia-dev-shm-pytes`
- `atom-los-contenedores-de-scion-traen-pytest-xdist-y-la-suite-completa-corre-con-n-4`
- `atom-los-gates-de-activación-de-cada-tipo-de-tarea-son-ruledoc-semilla`
- `atom-los-rituales-context-review-y-phase-describen-la-revision-de-contexto-con-deskops-review-y-la-regla`
- `atom-operational-primitives-model`
- `atom-phase-closeout-reconciles-pills-and-next-work`
- `atom-phase-gates-prevent-agent-skipping`
- `atom-phases-are-dependency-layers-of-tasks`
- `atom-pills-are-reusable-across-tasks`
- `atom-pills-are-transient`
- `atom-pills-carry-transitional-task-knowledge`
- `atom-pills-end-as-atoms-docs-or-deletion`
- `atom-pills-index-existing-and-bound-future-context`
- `atom-pills-reference-not-copy`
- `atom-primitives-encode-operational-rules`
- `atom-promotion-flattens-structured-source-sections-into-task-fields`
- `atom-promotion-needs-explicit-criteria`
- `atom-queue-run-all-saltea-en-esa-corrida-el-trabajo-que-quedo-en-espera-por-retry-y-sigue-con-los-siguien`
- `atom-queue-run-deja-en-pending-un-trabajo-cuyo-codigo-de-salida-esta-en-retry-exit-codes`
- `atom-reap-no-pierde-los-commits-del-ejecutor`
- `atom-reap-nombra-los-archivos-que-bloquean-el-cherry-pick-con-cualquier-idioma-de-git`
- `atom-review-attestations-state-only-what-was-actually-read`
- `atom-review-status-muestra-incomplete-para-un-recibo-dispuesto-como-incomplete`
- `atom-review-status-preserves-current-dispositions`
- `atom-rituals-precede-routines`
- `atom-role-prompts-are-tracked-documents-agent-files-are-materializations`
- `atom-role-tool-boundaries-and-evidence-surface`
- `atom-routine-based-task-execution`
- `atom-scion-coordinator-progresses-authorized-work`
- `atom-sin-modelo-una-tarea-se-activa-con-un-revisor-stub-declarado-como-perfil-de-runtime-no-con-un-recibo`
- `atom-subagent-runs-are-linked-to-session-logs-by-hash`
- `atom-task-aggregate-cierra-con-el-recibo-evidence-de-commit-sin-clausula-de-hijos`
- `atom-task-board-phases`
- `atom-task-closeout-checks-pill-knowledge-graduation`
- `atom-task-lifecycle-is-cli-runnable-end-to-end`
- `atom-tasks-enable-zero-context-subagents`
- `atom-un-dispatch-start-que-falla-antes-de-que-el-agente-arranque-no-gasta-intento`
- `atom-un-integrate-exitoso-pasa-a-done-los-integrate-fallidos-ya-presentes-en-origin`
- `atom-un-límite-de-intentos-no-autoriza-aceptar-una-contradicción`
- `atom-un-pass-focal-no-prueba-el-resto-del-artefacto`
- `atom-un-perfil-de-revisor-sin-instrucciones-de-sistema-se-rechaza-antes-de-correr`
- `atom-un-repo-con-tests-en-otro-lenguaje-declara-su-evidencia-de-closeout-con-un-test-py-que-corre-la-suit`
- `atom-una-disposicion-lee-toda-la-salida-del-revisor`
- `atom-una-nota-del-inbox-no-va-al-drawer-la-skill-el-ritual-drawer-triage-la-ayuda-de-promote-y-los-docs-l`
- `atom-una-revision-de-contexto-se-identifica-por-su-texto-y-su-motor`
- `atom-used-source-artifacts-are-deleted`
- `atom-work-is-board-routed-to-preserve-intent`
- `atom-workflow-role-model-routing`
- `atom-workflow-surfaces-have-operational-lifetimes`

## Dudosos para revision de una persona: 27

Se mudan por su primer grupo; el segundo grupo queda para decidir.

- `atom-canonical-project-identity-resolves-through-a-shared-registry-resolver`: capacidad / política — el "debe haber un solo resolvedor" es regla; el fallo por duplicado es comportamiento
- `atom-codebase-surfaces-generate-atom-candidates`: capacidad / definición — no describe un comando; es un método conceptual y no tiene código
- `atom-declared-materialization-targets-are-graph-nodes`: capacidad / definición — regla del extractor de grafo, que no vive en deskops
- `atom-desk-health-delegates-store-diagnostics-to-sldb`: política / capacidad — es regla de reparto, pero describe lo que hace `doctor` con el store
- `atom-desk-health-is-measured-by-cli-diagnostics`: capacidad / definición — define qué es salud del desk (errores vs alertas) y describe `doctor`
- `atom-desk-is-document-data-only`: política / definición — dice qué es `desk/` (solo datos de documentos), pero también prohíbe meter código ahí
- `atom-deskops-message-es-el-unico-comando-de-mensajeria-del-desk`: política / capacidad — "único comando" es regla; el contenido es el comportamiento de `message`
- `atom-deskops-models-are-sldb-documents`: política / definición — afirma qué son los modelos de deskops, sin decir "debe"
- `atom-deskops-resuelve-documentos-por-los-selectores-de-sldb`: capacidad / política — regla de que la resolución pasa por sldb, con ejemplos de comportamiento
- `atom-diagrams-generate-operational-models`: política / definición — dice qué es un diagrama en el sistema (genera modelos); poca norma
- `atom-diagrams-project-knowledge-relations`: definición / política — define qué proyecta un diagrama; el "debe proyectar" es implícito
- `atom-docs-materialize-atoms-for-humans`: política / definición — "los docs son materializaciones de átomos" es a la vez regla y definición (hay otro de definición casi igual: `atom-docs-are-human-facing-atom-materializations`)
- `atom-drift-checks-compare-atoms-materializations-implementation`: política / capacidad — dice qué compara `drift`, no cómo debe ser
- `atom-kgdb-owns-relations-between-knowledge-surfaces`: política / definición — reparto de dueños (kgdb) que hoy es historia: sldb absorbió kgdb (ADR)
- `atom-la-forma-de-cada-artefacto-la-declara-su-modelo-y-el-registro-genera-add-edit-list-show`: política / capacidad — regla de diseño y descripción de cómo se generan los comandos (como `atom-self-generating-spec-derived-cli`)
- `atom-las-capas-de-deskops-son-nucleo-operacion-y-mantenimiento-y-uso-en-paquetes-separados`: definición / política — define las tres capas y dice cómo deben separarse
- `atom-materializations-are-projections-not-read-surfaces`: definición / política — define qué es una materialización pero también prohíbe leerlas como fuente
- `atom-message-is-the-cross-desk-transport-verb`: política / definición — dice qué es `message` en el sistema; solapa con `atom-cross-desk-inbox-delivery-is-verifiable-and-acknowledgeable`
- `atom-reverse-traceability-is-derived`: política / definición — describe cómo es la trazabilidad inversa (derivada) más que lo que se debe hacer
- `atom-self-generating-spec-derived-cli`: capacidad / definición — describe cómo se arma el CLI; el mecanismo ya cambió en deskops2 (se deriva de las operaciones)
- `atom-sldb-extraction-reads-values-relative-to-the-template-s-own-text`: capacidad / definición — describe código de sldb, no de deskops; no es capacidad de deskops
- `atom-sldb-is-read-write-edit-surface`: política / definición — define el papel de sldb en deskops; el "debe" es implícito
- `atom-source-file-relations-make-knowledge-actionable`: política / definición — explica para qué sirven las relaciones con archivos; no es regla clara
- `atom-spec-to-visualization-pipeline`: capacidad / definición — media descripción de lo que hace `next --diagram` y media de una proyección que no está expuesta
- `atom-spec2viz-mirrors-sldb-for-diagrams`: definición / decisión — spec2viz fue retirado; es un hecho histórico más que una definición
- `atom-task-bundles-are-tracked-in-the-store-at-creation-time`: capacidad / política — comportamiento de `add task` que también es invariante ("nunca una tarea sin trackear")
- `atom-toda-escritura-de-deskops-pasa-por-la-transacción-de-sldb`: política / capacidad — regla de todo el código, pero con efecto observable (rollback)
# Informe de migrate.sh (specir)

- specir: `/home/jp/proyectos/SLDB_1/specir-m3e` @ `6887d4181027fe8eca19a3694cf55f81e0b8551c`
- lista: `desk/drawer/plans/modelo-coherente/m3-grupos-specir.yaml`
- proyecto: `/tmp/m3e-ensayo`
- duracion: 153 s

## Mudados: 30

- Capability: 11
- Constraint: 5
- Decision: 6
- Guideline: 5
- Term: 3

## No mudados: 12

- `atom-cambios-del-momento-del-retiro-de-spec2viz-bpmn-de-specir-y-clave-de-localstorage-de-specir-con-migr`: grupo 'otro': la tabla no lo muda
- `atom-el-cascaron-de-la-ui-de-specir-usa-los-tokens-de-papel-y-se-parece-a-la-maqueta`: grupo 'otro': la tabla no lo muda
- `atom-ir-ignora-en-git-los-artefactos-de-instalación-editable-y-de-bytecode`: grupo 'otro': la tabla no lo muda
- `atom-ir-no-tiene-goldens-de-spec2viz-la-paridad-se-acredita-por-pruebas-de-aceptacion`: grupo 'otro': la tabla no lo muda
- `atom-la-prueba-de-identidad-del-deshacer-por-mcp-compara-los-md-y-el-store-por-contenido-con-la-api-publi`: grupo 'otro': la tabla no lo muda
- `atom-las-filas-de-validate-de-la-matriz-de-spec2viz-remiten-a-sldb-notations-validate`: grupo 'otro': la tabla no lo muda
- `atom-las-pruebas-de-ir-encuentran-el-workspace-por-specir-workspace`: grupo 'otro': la tabla no lo muda
- `atom-las-pruebas-de-ir-no-dependen-de-spec2viz-el-marcador-parity-compara-contra-goldens`: grupo 'otro': la tabla no lo muda
- `atom-las-pruebas-de-paridad-de-ir-comparan-contra-goldens-congelados-de-spec2viz`: grupo 'otro': la tabla no lo muda
- `atom-la-ui-de-specir-vive-en-ir-ui-con-cascaron-de-pestanas-y-lentes-y-cliente-de-sldb-serve`: grupo 'otro': la tabla no lo muda
- `atom-propuesta-pendiente-de-jp-el-yaml-de-spec-queda-como-formato-de-autoría-e-intercambio-subordinado-al`: grupo 'otro': la tabla no lo muda
- `atom-specir-retirement-check-da-rc-0-spec2viz-sldb-fuera-del-inventario-y-sv-a17-acreditada-con-g5-opcion`: grupo 'otro': la tabla no lo muda

## De proceso (quedan como pills en specir): 0


## Dudosos para revision de una persona: 17

Se mudan por su primer grupo; el segundo grupo queda para decidir.

- `atom-el-nivel-de-escritura-del-mcp-se-fija-al-arrancar-el-servidor`: restricción / capacidad — un tool de nivel superior al permitido responde error (se comprueba), pero también describe cómo se fija el nivel al arrancar
- `atom-el-vocabulario-visual-y-el-resolvedor-de-vistas-ya-viven-en-sldb`: política / definición — dice dónde viven las piezas (hecho) y que specIR no las redefine (regla)
- `atom-la-aplicación-de-un-cambio-mcp-se-protege-con-guardas-por-documento-y-huella-global-en-nivel-2`: capacidad / restricción — describe el mecanismo de guardas; 'nunca el agente' es una regla que se comprueba
- `atom-la-skill-use-specir-describe-a-specir-como-quien-declara-y-extrae`: definición / otro — dice qué es specIR (declara y extrae, no dibuja), pero lo ancla al contenido de una skill
- `atom-la-ui-de-specir-vive-en-ir-ui-con-cascaron-de-pestanas-y-lentes-y-cliente-de-sldb-serve`: otro / capacidad (no mudado) — describe la estructura actual de la app de UI, no un comportamiento estable
- `atom-lo-desconocido-se-nombra-y-solo-un-humano-fuera-del-mcp-o-un-chequeo-determinista-verifica`: restricción / política — el agente no puede escribir verificado (se comprueba); también es el principio de conservar lo desconocido
- `atom-los-nombres-de-relacion-de-specir-quedan-acotados-con-un-resumen-con-hash`: capacidad / estándar — describe el recorte de edge_name; también fija una convención de nombres
- `atom-omg-es-referencia-conceptual-no-dependencia`: política / restricción — dice qué toma de OMG y qué no adopta; el 'no adopta' es una restricción
- `atom-por-qué-existe-specir-coherencia-entre-capas-para-agentes-de-código`: definición / decisión — dice para qué existe specIR; no lleva fecha ni decisor
- `atom-specir-depende-solo-de-la-api-pública-de-sldb`: restricción / política — prohíbe reimplementar o alcanzar módulos internos de sldb; también es el reparto de responsabilidades
- `atom-specir-es-un-repo-periférico-sobre-sldb-mcp-y-modelado-semántico`: decisión / definición — lleva 'Decisión del dueño del proyecto, 2026-11-11'; también define qué es specIR hoy
- `atom-specir-mcp-delega-en-mcp-extension-y-cli-py-no-importa-sldb-mcp`: capacidad / restricción — describe el comando; 'solo mcp_extension importa sldb.mcp' es una regla comprobable
- `atom-specir-no-depende-de-pron-adopta-contratos-no-código`: decisión / restricción — lleva 'Decisión del dueño del proyecto, 2026-11-11'; también prohíbe imports de pron
- `atom-una-capacidad-del-dominio-declara-su-audiencia-y-su-prueba-de-aceptacion`: estándar / capacidad — fija qué declara un CapabilityDoc (forma del modelo); también afirma qué capacidades hay en el store
- `atom-una-propuesta-de-cambio-del-mcp-es-un-lote-efímero-prevalidado`: capacidad / política — describe el mecanismo del lote; también es el contrato de que proponer y validar no escriben
- `atom-un-invariante-entre-piezas-es-una-regla-sobre-los-nodos-de-specir`: capacidad / restricción — describe cómo se deriva depends_on; la regla sembrada que prohíbe una dependencia es una restricción
- `atom-un-nodo-extraído-se-ancla-con-sldb-y-la-divergencia-con-el-código-se-calcula-según-su-origen`: política / capacidad — dice quién manda ante una divergencia (regla); también describe cómo se ancla (comportamiento)
