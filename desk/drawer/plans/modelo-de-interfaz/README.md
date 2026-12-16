# Plan: modelar la interfaz de un producto en specIR

Pedido de JP (16-12): la interfaz de un producto se declara en specIR, sobre IFML, y de ese modelo salen
la matriz por acción, la ficha de un screen lab, las tareas de pantalla, los datos de demo y las pruebas
de contrato. Aprobado el piloto el 16-12, tras el concilio (codex y agy: «aprobable con cambios»).

**En specIR va solo lo genérico.** Las specs de las pantallas de un producto, su migración y sus compuertas
viven en el repo de ese producto.

## Modelos

Se extienden (campos opcionales): `InterfaceScreenDoc`, `InterfaceActionDoc`, `ApiOperationDoc`, `PieceDoc`
y `PolicyDoc` (los niveles de acceso son políticas ordenadas, con sus verbos por defecto).

Nuevos: `InterfaceViewDoc` (subclase de pantalla), `InterfaceStateDoc`, `InterfaceMachineDoc`,
`InterfaceComponentDoc`, `InterfaceInstanceDoc` (con `fields`: lista de rutas), `EnvironmentDoc`
y `InterfaceExampleDoc`.

Relaciones: `belongs_to` incluye la acción (su vista dueña), la vista, el estado y la instancia;
`triggers` sale también de un estado; `navigates_to` llega también a un estado; `invokes` sale también de
una vista o instancia; nuevas `instance_of`, `appears_in`, `uses_machine`, `owned_by`, `covers`,
`concerns`, `deploys` y `activates`; `governed_by` gobierna también una acción u operación.

Transición: `estado -triggers-> acción(event, guard) -navigates_to-> estado`.

## Lo derivado

- Existe: la operación invocada está verificada. Si no: falta la operación, el servicio o el paquete,
  según la pieza dueña (`owned_by`).
- Disponible: el ambiente la despliega (`deploys`) y, si es paquete, la activa (`activates`).
- Permitida: el nivel alcanza.
- Nivel: la política que la acción declara; si no, la que incluye el verbo del permiso.

## Proyecciones

Matriz por acción (JSON con esquema), ficha del lab, tareas de pantalla (Validation mínima y una fase
final), y chequeo de contrato de los datos de demo. specIR las entrega como datos; no dibuja, no ejecuta
pruebas del producto y no escribe en su desk.

## Pospuesto

Cifras, términos como modelo, grilla pantalla × componente y enlace entre stores (el producto lleva una
copia del catálogo de su librería).
