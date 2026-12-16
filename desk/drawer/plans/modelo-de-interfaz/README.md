# Plan: modelar la interfaz de un producto en specIR

Pedido de JP (16-12): «todo lo podemos meter a specIR, hay que modelarlo». Responde además la nota
`20261215-165126` de antonia-lab («notación de pantalla con UX y semántica de negocio»).
**Solo diseño. Nada está implementado. Pasa por el concilio y por JP.**

Medido el 2026-12-16 sobre specIR `ef4b11f`, antonia-lab `dev` (robocop2, `c26c630ec`) y
shared_ui-estilos `origin/main` (`3fd533a`, donde vive `docs/matriz/`).

## 0. La idea en una página

La interfaz de un producto son **documentos en el store del producto**, con los tipos de specIR.
La matriz, el screen lab, las tareas, los datos de demo y las pruebas son **lecturas** de ese store.

- Se extiende IFML; no se crea otra notación ni otro esquema.
- Se reutiliza: `Interface*`, `ApiOperationDoc`, `ApiFieldDoc`, `DomainEntityDoc`, `CapabilityDoc`,
  `PieceDoc`, la procedencia (`origen`, `verificacion`), la sección `description`, `RuleDoc` y `ViewDoc`.
- **Lo que se puede derivar no se escribe**: el estado del destino, el nivel mínimo, la reutilización de
  un componente, la habilitación de una acción y los estados técnicos repetidos.
- specIR declara y extrae. El screen lab, las tareas y las pruebas los ejecuta el consumidor.

Por qué esto y no el YAML de hoy, medido:

| Hoy | Problema |
|---|---|
| `acciones.yaml` declara `nivel: operador_editor` | `niveles.yaml` dice que ese no es un nivel; el generador publica otro, derivado del permiso |
| `agentes-configuracion/matriz.ts` lleva `SIN_SERVICIO` a mano | La matriz dice «existe» y el ambiente no lo tiene desplegado: falta el eje ambiente |
| `docs/matriz`: 12 pantallas, 24 vistas, 100 estados, 42 `sin_maquina` | Los estados técnicos se repiten vista por vista |
| `celdas.yaml` (16 celdas, 67 vistas) y `docs/matriz/pantallas` | Dos árboles de pantallas distintos para el mismo panel |
| La ficha del lab dice «falta en specIR» | `InterfaceScreenDoc` solo tiene `route` y `component` |

## 1. Modelos

### 1.1 Existentes que se extienden

Todos los campos nuevos son opcionales, para no romper los stores que ya llenó `extract_frontend`.

| Modelo | Campos nuevos | Por qué |
|---|---|---|
| `InterfaceScreenDoc` | `question`, `main_action` (export id de una acción), `decides`, `exists_if` | Semántica de la vista y condición de existencia (un paquete) |
| `InterfaceControlDoc` | ninguno | Sigue siendo lo observado en el código |
| `InterfaceActionDoc` | `verb` (eliminar, publicar…), `status_note` | El verbo da el nivel por defecto; `event` ya existe |
| `InterfaceFieldDoc` | `path` (`items[].nombre`) | El campo del contrato que se muestra |
| `ApiOperationDoc` | `service`, `version`, `operation`, `permission`, `request_schema`, `response_schema` | Atadura y prueba de contrato. Los `*_schema` son direcciones `archivo#puntero` al OpenAPI, no copias |
| `PieceDoc` | `kind` (servicio, paquete, librería, app), `ring` | Dueño del destino de una acción |

La descripción legible es la sección `description` que todo nodo ya tiene.

### 1.2 Nuevos

Todos son `SpecIRNodeDoc`, así que traen `title`, `description` y procedencia.

| Modelo | Campos propios | Qué es |
|---|---|---|
| `InterfaceViewDoc` (subclase de `InterfaceScreenDoc`) | `order` | Vista dentro de una pantalla o de otra vista (IFML: contenedores anidados). El nombre evita chocar con `ViewDoc` de sldb |
| `InterfaceShellDoc` (subclase de `InterfaceScreenDoc`) | | El armazón, declarado una vez |
| `InterfaceStateDoc` | `kind` (cargando, vacio, listo, error, sin_permiso, abierto, recorrido, propio), `machine_state` | Estado de una vista, del armazón o de una máquina. No es `StateDoc`, que es de una entidad del dominio |
| `InterfaceMachineDoc` | `machine` (`agente.maquina`, `crearMaquinaDeVista`) | Juego de estados y transiciones compartido; se declara una vez y las vistas lo usan |
| `InterfaceComponentDoc` | `package`, `subpath`, `props`, `variants`, `own_states`, `availability` (existe, falta, duplicado), `duplicate_of` | Pieza del catálogo de la librería |
| `InterfaceInstanceDoc` | `variant`, `slot`, `order` | Uso de una pieza en una vista o en el armazón |
| `AccessLevelDoc` | `order`, `scope`, `role`, `default_verbs` | Escalera de niveles; `default_verbs` es la `matriz_base` de `niveles.yaml` |
| `FigureDoc` | `definition`, `source` | Una cifra con una sola definición |
| `TermDoc` | `page` | Término del glosario; `page` apunta a la página existente |
| `EnvironmentDoc` | `kind` (demo_generada, lab_sembrado, real), `seed` | Con qué datos se ve |
| `InterfaceExampleDoc` | `data` (por operación), `state` | Solo ejemplos curados; la demo generada no se guarda |

`TermDoc` es nuevo solo si el modelo de `wiki-spec/termino/` no puede ser destino de una arista (P3).

### 1.3 Relaciones

Ampliadas (cambia `source_types` o `target_types`, que son dato):

| Relación | Queda |
|---|---|
| `belongs_to` (many_to_one) | control → pantalla o instancia; vista → pantalla o vista; estado → vista, armazón o máquina; instancia → vista o armazón; campo → instancia |
| `triggers` | control **o estado** → acción |
| `navigates_to` | acción → pantalla, vista **o estado** |
| `invokes` | acción → operación (escritura); **vista o instancia** → operación (lectura) |

Nuevas:

| Relación | De → a |
|---|---|
| `instance_of` (many_to_one) | instancia → componente |
| `appears_in` | instancia → estado (atributo `variant` si cambia por estado) |
| `uses_machine` | vista → máquina |
| `owned_by` (many_to_one) | acción u operación → `PieceDoc` |
| `requires_level` | acción → nivel (solo la excepción a `default_verbs`) |
| `concerns` | vista → `DomainEntityDoc` |
| `shows` | vista o instancia → cifra |
| `uses_term` | vista → término |
| `covers` | acción → `CapabilityDoc` (las features `F01`, `N05`) |
| `deploys` | ambiente → `PieceDoc` |

Una transición es IFML puro: `estado --triggers--> acción(event) --navigates_to--> estado`.

**Verificar antes de implementar:** que `source_types` y `target_types` acepten subclases. Si no,
`InterfaceViewDoc` y `InterfaceShellDoc` se nombran en cada lista.

### 1.4 Lo derivado (no hay campo)

- **Estado del destino** de una acción:
  - `existe`: invoca una `ApiOperationDoc` `observado`, con `handled_by`;
  - `falta_operacion`: su `owned_by` es una pieza `observado` sin esa operación;
  - `falta_servicio` / `falta_paquete`: su `owned_by` es una pieza solo `declarado`, según `kind`.
- **Habilitación**: §4.5.
- **Nivel mínimo**: el `requires_level` si lo hay; si no, el nivel cuyo `default_verbs` contiene el verbo
  del `permission` de la operación; sin operación, el `verb` de la acción.
- **Estados de una vista**: los de su máquina más los propios. Un estado propio con el mismo `kind` reemplaza.
- **Reutilización** de una pieza: instancias, vistas y pantallas que llegan por `instance_of`.

### 1.5 Reglas (`RuleDoc`)

**Hay que cambiar una.** `rule-specir-action-invokes-an-api-operation` es `error`: hoy rechazaría las
26 acciones sin destino de antonia-lab. Queda: invoca, o navega, o tiene `owned_by`.

Nuevas, todas `on_check`:

| Regla | Severidad |
|---|---|
| Una instancia tiene exactamente una pieza | error |
| Una vista tiene pregunta, acción principal y entidad | alert |
| Todo estado que no es inicial tiene una acción que llega a él | alert |
| Una cifra tiene una definición (dos cifras con el mismo título se reportan) | alert |
| Pieza `existe` sin ninguna instancia | alert |
| Acción sin nivel derivable | error |
| Campo atado a un atributo que la operación no devuelve | error (ya existe: `bound_to`) |

Las invariantes de un solo documento van como validadores del modelo (`duplicate_of` exige
`availability: duplicado`).

### 1.6 Dónde vive cada cosa

| Documentos | Store |
|---|---|
| Modelos, relaciones, reglas, notaciones | specIR (se siembran con `specir install`) |
| Componentes (`InterfaceComponentDoc`) | shared_ui-estilos, con la librería |
| Pantallas, vistas, acciones, niveles, ambientes, ejemplos | antonia-lab, con el producto |
| Operaciones y campos de API | antonia-lab, extraídos de sus contratos; nunca a mano |

antonia-lab enlaza el store de la librería. **Verificar (P2):** aristas tipadas entre stores enlazados.

## 2. Notación

Extensión de `ifml.yml` (datos; sin código por notación):

| Glifo | Modelo | Forma |
|---|---|---|
| Armazón | `InterfaceShellDoc` | `boundary-box`, `«shell»` |
| Vista | `InterfaceViewDoc` | `boundary-box` anidada por `belongs_to` |
| Estado | `InterfaceStateDoc` | `rounded-box`, `«state»` |
| Instancia | `InterfaceInstanceDoc` | `box`, `«view component»` |
| Operación | `ApiOperationDoc` | la de ORCA/capas, `«data binding»` al enlazar |

Los glifos de vista y armazón van **antes** que el de pantalla, porque son subclases.

Tres `ViewDoc` sobre la misma notación, para que ningún diagrama tenga todo:

| Vista | Muestra |
|---|---|
| `view-specir-screens` (existe) | pantallas, vistas y navegación |
| `view-specir-view-states` (nueva) | una vista: estados, eventos y piezas |
| `view-specir-bindings` (nueva) | una vista: acciones, operaciones, dueño y nivel |

La matriz pantalla × componente no es un diagrama de flujo: se declara como notación de grilla
(`draw: cell`, como `component-view-matrix.yml`) con la instancia como arista reificada. **Sin probar (P4).**

## 3. Ejemplo real: `agentes.configuracion`

Notación de lectura: `id: Modelo {campos}` y `a -rel-> b`. En el store cada línea es un documento.
Los niveles y operaciones son los de `acciones.json`; las preguntas son propuesta y debe validarlas JP.

```yaml
# Pantalla y vistas (de celdas.yaml)
agentes-configuracion: InterfaceScreenDoc
  title: Agentes · Configuración
  route: "#/c/agentes.configuracion"
  description: >-          # tal cual descripciones.yaml
    Reúne todo lo que define cómo es un agente y por dónde habla: su lista, su editor, sus conexiones
    a canales, las integraciones y la agenda. Cambia poco y sirve para dejar el agente listo antes de
    publicarlo. Lo usan las personas con rol de editor o administrador de la cuenta.

vistas:                    # InterfaceViewDoc, cada una belongs_to su padre
  agentes: {children: [crear, agente: [lienzo, editor, versiones, zonas, flujos]]}
  conexiones: {children: [conexion: [estado, ajustes, widget]]}
  integraciones: {children: [app, conectar]}
  agenda: {}

# La vista lista de agentes, completa
v-agentes: InterfaceViewDoc
  title: Agentes
  question: ¿Qué agentes tengo y en qué estado están?
  main_action: InterfaceActionDoc:abrir-agente
  decides: Cuál abrir, crear o eliminar
  component: Agentes            # símbolo React observado
v-agentes -belongs_to-> agentes-configuracion
v-agentes -concerns->   DomainEntityDoc:agente
v-agentes -uses_term->  TermDoc:agente-como-concepto
v-agentes -uses_machine-> m-lectura

m-lectura: InterfaceMachineDoc {machine: crearMaquinaDeVista}   # una vez para todo el panel
  estados: [cargando, vacio, listo, error, sin-permiso]
  transiciones:
    cargando -> onDone -> listo | vacio
    cargando -> onError -> error | sin-permiso
    error    -> reintentar -> cargando

op-agentes-listar: ApiOperationDoc          # extraída del OpenAPI, origen: observado
  service: agentes, version: v1, operation: agentes_listar
  method: POST, route: /agentes/v1/listar, permission: agentes:leer
  response_schema: components/agentes_contrato/.../snapshot-v1.json#/openapi/components/schemas/PaginaDeAgentes
v-agentes -invokes-> op-agentes-listar

# Piezas e instancias
i-tabla: InterfaceInstanceDoc {variant: navegable}
i-tabla -instance_of-> InterfaceComponentDoc:tabla
i-tabla -belongs_to->  v-agentes
i-tabla -appears_in->  listo
f-nombre: InterfaceFieldDoc {path: "items[].nombre"}   # -belongs_to-> i-tabla, -bound_to-> ApiFieldDoc
f-estado: InterfaceFieldDoc {path: "items[].estado"}

i-encabezado -instance_of-> InterfaceComponentDoc:encabezado-de-pantalla   # appears_in los cinco
i-estados    -instance_of-> InterfaceComponentDoc:estados-de-vista         # cargando, vacio, error, sin-permiso

# Acciones
eliminar-agente: InterfaceActionDoc {verb: eliminar, event: click}
control-eliminar -triggers-> eliminar-agente        # el control lo observa extract_frontend
eliminar-agente -invokes->  op-agentes-eliminar     # permission: agentes:eliminar
eliminar-agente -owned_by-> PieceDoc:agentes        # kind servicio, anillo 2
eliminar-agente -covers->   CapabilityDoc:N01-eliminar-un-agente
eliminar-agente -navigates_to-> confirmar-eliminar  # estado propio: diálogo abierto
# derivado: destino existe; nivel mínimo admin

abrir-agente: InterfaceActionDoc {verb: ver_detalle}   # -navigates_to-> v-agente

# Ambiente
lab-pnl: EnvironmentDoc {kind: lab_sembrado, seed: "despliegue/recorrido/sembrar_demo.py, Ferretería Los Aromos"}
lab-pnl -deploys-> PieceDoc:agentes, PieceDoc:tools, PieceDoc:dispatch   # no agenda ni cambios
ej-agentes: InterfaceExampleDoc {state: listo, data: {agentes_listar: {items: [{nombre: "Atención (ejemplo)", estado: publicado}]}}}
```

Con `lab-pnl` sin `deploys` hacia `agenda` ni `cambios`, `SIN_SERVICIO` de `matriz.ts` sale solo.

La pantalla entera tiene 20 acciones, todas con destino existente: 6 de usuario, 8 de editor,
5 de admin y 1 de revisor.

## 4. Proyecciones

Todas salen de **una** lectura nueva y genérica: el árbol pantalla › vista › estado › instancia con sus
atados, en JSON. Es la extensión de `specir ux dictionary` (hoy: controles por vista), no un comando nuevo.
Cada salida lleva la revisión del store y nunca se edita.

### 4.1 Matriz por acción

Filas: acciones. Columnas: celda, vista, destino (tipo y nombre), estado derivado, nivel, operación,
capacidad. `ViewDoc` compuesta (`sections` por `InterfaceActionDoc` con `edges`) evaluada por `run_view`.
El estado derivado y el nivel piden `computed` con caminos; si `computed` no alcanza, los calcula la
lectura de specIR (P5). Reemplaza `acciones.json`, `trabajo.json`, `acciones.html` y `matriz-por-accion.md`.

### 4.2 Matriz pantalla › vista › componente

Filas: `InterfaceComponentDoc`. Columnas: pantalla › vista › estado. Celda: instancia y variante.
Los estados de máquina se muestran plegados en una columna por máquina, que es lo que reclamó el concilio
(61 de 100 columnas iguales). Totales por fila: la reutilización.

### 4.3 Screen lab

Lo sigue ejecutando antonia-lab, con las piezas reales de la librería; consume el JSON en vez de leer YAML.

- Barra lateral (un eje): pantalla › vista › estado.
- Encabezado (el otro): piezas, con su filtro.
- Ficha por elemento: `description`, pregunta, acción principal, entidad, cifras, términos, piezas, atados,
  acciones con destino, estado y nivel, ambiente, rol, procedencia.

Desaparecen `ficha.generado.json` como generador propio, `descripciones.yaml` y `componentes.yaml`.
`revisiones.yaml` queda: es registro de lo que alguien aprobó, no modelo.

### 4.4 Tareas de pantalla

Una por `InterfaceScreenDoc` (no por vista), con `inherit_acceptance_context: false`:

- Goal y Scope: vistas, acciones y niveles, desde la lectura; `references`: los documentos, no copias.
- Validation: `npm run build` y la prueba unitaria **de esa pantalla**, obligatoria (hoy dice «si existe»).
- Sin criterio heredado de la macro.

La crea `deskops`, con `add task --from-yaml`; specIR entrega el contenido. Para que sea repetible
(crear las que faltan, no duplicar) hace falta que deskops lo soporte: **nota a su inbox**, no un script.

### 4.5 Habilitación de acciones

`habilitada(acción, ambiente, nivel)` = destino `existe` **y** el ambiente `deploys` la pieza **y** el
nivel alcanza. La proyección entrega una tabla con el motivo cuando es falso:

| Causa | Control |
|---|---|
| destino `falta_*` | visible, deshabilitado, «todavía no está disponible» |
| no desplegado en el ambiente | visible, deshabilitado, «no está en este ambiente» |
| nivel insuficiente | lo que decida el producto (hoy: no se permite) |

El frontend importa esa tabla; nada se escribe a mano.

### 4.6 Datos de demo y prueba de contrato

- **Demo**: por operación de lectura, se genera desde `response_schema` (las escrituras, desde
  `request_schema`). Un `InterfaceExampleDoc` curado manda sobre lo generado.
- **Prueba, una por vista**: para cada operación que la vista invoca, el dato de demo valida contra el
  esquema, y cada `InterfaceFieldDoc.path` existe en él. La ejecuta antonia-lab con un validador de JSON
  Schema estándar; specIR entrega la lista (vista, operación, esquema, ejemplo).
- El generador de datos es del consumidor (una librería estándar de datos desde JSON Schema); ninguna pieza
  del workspace lo hace hoy.

### 4.7 De dónde salen los hechos

| Hecho | Fuente |
|---|---|
| Operaciones y campos | OpenAPI de `snapshot-v1.json` (con `x-antonia.permiso`). Extensión del extractor de rutas y FastAPI: leer OpenAPI |
| Controles, rutas, navegación | `extract_frontend` |
| Estado verificado de un destino | las comprobaciones de `generar_acciones.py` (handler, prueba, migración, RLS, paridad QA) quedan en antonia-lab y escriben `verificacion` y `evidencia` |
| Intención (pregunta, acción principal, estados propios) | declarado |

**Riesgo conocido:** `extract_frontend` crea pantallas por componente React. Lo declarado y lo observado
tienen que unirse por `route` y `component`, o habrá dos árboles. Es la fase 0.

## 5. Migración

Regla: una sola fuente en cada momento. Se migra, se genera el formato viejo desde specIR para comparar
**el contenido** (no byte a byte) y se borra el YAML.

| Origen | Destino |
|---|---|
| `celdas.yaml` | pantallas y vistas; `destino` → vista que contiene la acción; dominio y aspecto → tags |
| `niveles.yaml` | `AccessLevelDoc` |
| `acciones.yaml` | `InterfaceActionDoc` + `owned_by`, `invokes`, `covers`; **se descarta `nivel`** (se deriva); `justificacion` → `description`; `qa` → `evidencia` |
| `descripciones.yaml` | `description` de cada nodo |
| `componentes.yaml` (lab) y `docs/matriz/componentes` | un solo `InterfaceComponentDoc` por pieza |
| `docs/matriz/armazon.yaml` | `InterfaceShellDoc`, instancias y estados |
| `docs/matriz/pantallas` | solo lo semántico (pregunta, acción principal, decide, piezas, campos), **reubicado sobre el árbol de `celdas.yaml`** |
| `maquinas.yaml` | `InterfaceMachineDoc` |
| `cifras.yaml`, `terminos.yaml` | `FigureDoc`, `TermDoc` |
| `operaciones.yaml` | nada: se extrae de los contratos |
| `ambiente-sembrado.json`, `SIN_SERVICIO` | `EnvironmentDoc` y `deploys` |

La carga se hace con las operaciones de `sldb`, en un solo lote por fase. Si falta una operación de
carga, se pide a sldb.

### DAG

Las estimaciones son tiempo de agente, sin contar revisiones ni decisiones.

| Id | Repo | Qué se implementa | Después de | Estimado |
|---|---|---|---|---|
| F0 | specIR, sldb | Pruebas de P1–P5 sobre un caso sintético | aprobación | 2 h |
| M1 | specIR | Modelos, relaciones y reglas, con pruebas de rechazo | F0 | 3 h |
| M2 | specIR | `ifml.yml` extendido y las tres vistas | M1 | 1 h |
| M3 | specIR | Lectura JSON (`ux dictionary` extendido) | M1 | 3 h |
| M4 | specIR | Extractor de OpenAPI | M1 | 2 h |
| L1 | shared_ui-estilos | Catálogo de componentes en su store | M1 | 2 h |
| A1 | antonia-lab | Carga de `agentes.configuracion` (piloto) y sus proyecciones | M3, M4, L1 | 4 h |
| — | JP | **Gate:** el piloto se ve en el lab y se aprueba | A1 | |
| A2 | antonia-lab | Resto de pantallas; los YAML se borran | gate | 6 h |
| A3 | antonia-lab | Lab, habilitación, demo y pruebas de contrato | gate | 5 h |
| D1 | deskops | Tareas de pantalla repetibles (por nota) | M3 | 2 h |

M1, M2, M3 y M4 son el mismo repo: van en serie en un worktree. El camino crítico hasta el gate es
F0 → M1 → M3 → A1. El DAG en datos está en `dag.yaml`.

## 6. Preguntas abiertas

Para JP:

1. **¿Qué árbol de pantallas manda?** `celdas.yaml` y `docs/matriz` no coinciden. Recomiendo `celdas.yaml`,
   que es el que usan el panel y las tareas, y de `docs/matriz` tomar solo la semántica.
2. **Niveles y roles.** `docs/matriz` usa dueno, atencion y editor; los contratos usan usuario, revisor,
   editor y admin. Recomiendo los de los contratos.
3. **¿Se descarta el `nivel` declarado en `acciones.yaml`?** Recomiendo que sí: hoy no es el que se aplica.
4. **¿El catálogo de componentes vive en shared_ui-estilos?** Recomiendo que sí.
5. **¿«Falta» se declara como `PieceDoc` sin código?** Recomiendo que sí: la diferencia declarado/observado
   ya es la que specIR mide.

A verificar en F0:

- **P1.** ¿Las relaciones aceptan subclases como origen y destino?
- **P2.** ¿Hay aristas tipadas entre stores enlazados?
- **P3.** ¿Las páginas de `wiki-spec/termino/` pueden ser destino, o hace falta `TermDoc`?
- **P4.** ¿La grilla (`draw: cell`) sirve sobre un nodo reificado?
- **P5.** ¿`computed` de una `ViewDoc` alcanza para el estado derivado y el nivel?

Para el concilio:

- ¿Un documento por estado y por campo es demasiado? Con máquinas compartidas los estados bajan mucho; los
  campos los genera el extractor o la carga. Alternativa: lista de rutas en la instancia, y se pierde
  `bound_to`.
- Las pruebas de comprensión y los textos de bienvenida de la nota de antonia-lab **quedan fuera** de esta
  versión; el modelo no los impide.
