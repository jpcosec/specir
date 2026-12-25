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
