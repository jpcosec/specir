---
id: task-problema-de-workflow-sobretesteo-en-microtareas-de-ui-y-criterios-escritos-a-mano-antonia-lab-16-12
status: deferred
summary: ''
tags:
- source:inbox
current_node: ''
history: []
references: []
depends_on: []
pills: []
files: []
pointers: []
task_type: ''
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Problema de workflow: sobretesteo en microtareas de UI y criterios escritos a mano (antonia-lab, 16-12)

## Rationale

_Explain why this task exists or the business driver behind it._

Promoted from the inbox note `desk/inbox/20261216-134508-alert-problema-de-workflow-sobretesteo-en-microtareas-de-ui-y-criterios-escritos-a-mano-antonia-lab-16-12.md`.

## Goal

_Describe the concrete result this task must produce._

Triage and resolve the inbox message promoted from `desk/inbox/20261216-134508-alert-problema-de-workflow-sobretesteo-en-microtareas-de-ui-y-criterios-escritos-a-mano-antonia-lab-16-12.md`.

## Scope

_State what is in scope and what is out of scope._

_Describe the incoming message with enough evidence to triage._

Incidente de workflow en antonia-lab, 16-12-2026: sobretesteo en las microtareas de UI y criterios escritos a mano. JP pidió dejarlo descrito en los inboxes de deskops y specIR porque cree que hay un problema del workflow, no solo de una tarea.

QUÉ SE ESTABA HACIENDO
La macro UI-C5-S reconstruye el panel del cliente de antonia-lab en 16 pantallas:
- S0 a S0d son la base: armazón, screen lab y lab de demo sembrado.
- Son 14 microtareas, una por pantalla (task-ui-c5-s-pantalla-*), cada una task.code con depends_on a S0 y S0b.
- F2 es la tarea de cierre, «pruebas una sola vez».
Ejecuta un coordinador (Claude Code, en robocop2) con ejecutores de Claude Code sonnet en paralelo, cada uno en su worktree.

QUÉ PASÓ (medido en los jsonl de las sesiones de los ejecutores)
- agentes.configuracion: 83 min en total, 69 esperando procesos (490 llamadas a herramientas).
- agentes.palancas: 67 min, 41 esperando.
- home: 28 min, 18 esperando.
- conversaciones.configuracion: 29 min, 10 esperando.
Las esperas más largas, de 4 a 6 min cada una, fueron:
- un navegador recorriendo todas las rutas del panel para comprobar la consola limpia;
- capturas claro y oscuro de cada vista (34 en una pantalla de 17 vistas), que el ejecutor además miraba una por una;
- commits encadenados con regeneraciones.
A las 13:30, después de unas 5 horas, iban 2 de 16 pantallas integradas.

LO QUE CORRÍA CADA MICRO (encargo /mnt/ssd/tmp/x-ui-<g>/brief.md)
1. npm run build.
2. vitest de su pantalla, de src/shell y de ui/lab, o sea, del armazón entero.
3. consola_limpia.py con navegador, sobre todas las rutas.
4. Capturas claro y oscuro de cada vista.
5. pytest test_reglas_estaticas.py -k q1.
6. comparar.py: duplicación de todo el repo.
7. lizard -w.
8. La plantilla genérica del encargo (scripts/brief-tarea.md), además: «Al final: make -C plataforma check, resultados_vigentes.py y comparar.py».
La Validation de la tarea en el desk decía solo «npm run build», y su Implementation Path decía «Solo compilar (npm run build) por tarea». El encargo dice «las resoluciones del coordinador mandan donde difieran de la tarea», así que la lista del coordinador pisó la del desk.

CAUSAS
1. El criterio de la macro bajó a las micro. JP dio un criterio de terminado para el panel completo: estética oficial, usable de punta a punta, sin errores en consola, con datos de demo y ficha del lab. El coordinador de la laptop lo reenvió, y el de robocop2 lo copió en el Done When de las 14 micro y en las notas de cada encargo. Cada micro intentó cumplir en su pantalla lo que se verifica una vez en F2. Nada en deskops lo detectó: inherit_acceptance_context era false, pero el texto se copió a mano.
2. El encargo del ejecutor no lo arma deskops. Lo arma un script propio del coordinador (lanzar-tarea.sh y brief-tarea.md) con una plantilla genérica que agrega pruebas de plataforma a toda tarea, más «notas del coordinador» que mandan sobre la tarea. deskops dispatch no se usó, porque no se adaptaba al runtime (herdr con Claude Code u opencode).
3. No se usaron los niveles de prueba que deskops ya tiene: deskops test targeted para la micro y deskops integrate --phase para la fase. Cada micro corrió su propia versión de «todo».
4. Los criterios de UI se redactan a mano. La matriz por acción (plataforma/catalogo/ux/acciones.yaml), la ficha del lab y los Done When de las pantallas se escriben a mano y en varios lugares. No hay una fuente modelada de la que salgan qué vistas, estados, acciones y datos tiene cada pantalla, y por tanto qué hay que verificar y en qué nivel.
5. No se midió temprano. El costo se vio con dos pantallas ya pasadas. Ni el closeout ni el coordinador registran cuánto tardó la validación de una micro.

LO QUE SE CORRIGIÓ EN ANTONIA-LAB (16-12)
- Micro: Validation = build más el vitest de esa pantalla; Done When propio: vistas montadas, acciones en su control con su nivel, faltantes deshabilitadas.
- F2: todo lo pesado, una sola vez.
- brief-tarea.md: valida solo con la Validation de la tarea.
- Medir la espera de la primera micro de cada tanda; si pasa del 30 %, corregir antes de seguir.

PEDIDO A DESKOPS
1. Validación por nivel: una hija de aggregate valida con test targeted. add task y doctor avisan de comandos pesados en su Validation, según una lista configurable (navegador o playwright, e2e, capturas, check completo, mediciones, mutaciones).
2. doctor marca la micro cuyo Done When o Validation repite el de su macro.
3. dispatch, o una salida de deskops que un coordinador externo pueda usar (por ejemplo «deskops brief <task>»), arma el encargo solo con la Validation de la tarea, para que no haga falta un script propio. El closeout de la micro pide solo el recibo de test targeted.
4. Fase de pruebas explícita en el aggregate, que integrate --phase corre una vez. doctor avisa si un aggregate con micros de código no la tiene.
5. Presupuesto de tiempo: registrar la duración de la validación por tarea y avisar cuando una micro pasa de N minutos.
6. La skill deskops-workflow: una sección «pruebas por nivel», nunca bajar el criterio de la macro y el encargo siempre desde deskops.

PEDIDO A SPECIR
JP decidió (16-12) que la interfaz se modela en specIR, sobre IFML y los Interface* de sldb. Hay que agregar:
- vista y estado con transiciones;
- componente compartido e instancia;
- atadura de datos a operaciones del contrato;
- pregunta, acción principal y entidad;
- nivel de acceso;
- destino de cada acción (servicio o paquete, y si existe o falta);
- ambiente de datos;
- descripción en texto.
Desde ese modelo se generan la matriz, el screen lab, las tareas de pantalla, los datos de demo y las pruebas de contrato. Las tareas de pantalla deben salir con la Validation mínima y sin heredar el criterio de la macro; así el sobretesteo no depende de que alguien lo redacte bien. Un agente de specIR (w6V:p75) ya está escribiendo la propuesta de modelo, solo diseño, en ~/AntonIA/presentaciones/modelo-ui-specir/propuesta.md.

Contacto: coordinación de antonia-lab, sesión de la laptop de JP (herdr w6V:p2). Coordinador en robocop2: w14:p1E.

## Implementation Path

_Outline the expected implementation route or affected surface._

To be defined when the task is promoted.

## Validation

_List the checks required before this task can close._

- 

## Done When

_Name the observable condition that makes the task complete._

The message is resolved, answered, or promoted into active work.
