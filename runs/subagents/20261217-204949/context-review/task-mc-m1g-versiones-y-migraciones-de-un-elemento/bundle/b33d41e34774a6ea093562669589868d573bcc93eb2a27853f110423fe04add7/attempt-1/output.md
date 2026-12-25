## REFORMULACION
- **Propósito:** poder declarar que un elemento está en un lugar y migrará a otro, o documentar varias versiones de una interfaz.
- **Resultado:** el spec indica qué versión está vigente, cuál viene y qué reemplaza a qué. Concretamente: relaciones `prov/wasRevisionOf` y `dcterms/isReplacedBy`, una relación `retirement-reason`, formas SHACL con nombre, un comando `specir migrations` y un test.
- **Repo:** `kimun-plugin-specir` (`../../kimun-plugins/kimun-plugin-specir`), con edición en `packages/specir/onto`, `packages/specir/cli` y `tests/test_plugin.py`.
- **Límites:** no se migra código. La tarea depende de `task-mc-m1f-implementado-exige-comprobacion`.

## AMBIGUEDADES
1. **Existencia de `vocab.dcterms`.** Cita: "vocab/dcterms \"1.0.0\" al :requires". El input no confirma que esté compilado. Para seguir habría que inventar que existe; el pill pide pedirlo por el inbox de kimun si falta.
2. **Alcance del test de la suite.** Cita: "tests/test_kimun_plugin_suite.py de specIR". Ese archivo no figura en Scope ni en `files`, y la validación lo ejecuta desde la raíz de specIR sin `cd`. No se sabe si debe modificarse o solo ejecutarse.
3. **Comportamiento de `IsNotRetired` sin `spec-status`.** Cita: "IsNotRetired (spec-status con sh/in [por-implementar implementado])". No dice si un elemento sin `spec-status` cumple o viola la forma.
4. **Tipo de `retirement-reason`.** Cita: "Relación nueva retirement-reason {:kind :property}". No indica rango ni tipo de dato.
5. **Fixture del test de versiones.** Cita: "dos versiones de una InterfaceScreen conviven". No dice qué fixture declara esa clase; el pill nombra `tests/fixtures/blog-store`, pero no confirma que contenga `InterfaceScreen`.
6. **`files: []` frente a rutas tocadas.** Cita: "files: []" en el TaskDoc, y Scope lista rutas concretas. No queda claro si el campo debe rellenarse.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas previstas:** `onto.clj`, `pkg.edn`, `cli.clj` (modelo: `capabilities`), `tests/test_plugin.py`, `scripts/refresh_manifests.py`, y la vocabulario compilado de dcterms.
- **Cambios previstos:** requires en `onto.clj` y `pkg.edn`; relación `retirement-reason`; cinco formas con nombre y dos formas `Violation` (`RetiredElementSaysWhy`, `ReplacementIsImplemented`) con prefijo `specir.onto/`; comando `migrations` en `cli.clj`; un test nuevo con `_declared_workspace`, `_ok` y `_shape_findings`.
- **Dependencias:** `task-mc-m1f` implementada, vocabulario dcterms compilado, y `refresh_manifests.py` tras editar paquetes.
- **Validaciones futuras:** `pytest -q tests/test_plugin.py` con `KIMUN_BIN`; `kimun pkg check --lean`; `pytest -q tests/test_kimun_plugin_suite.py` con `PYTHONHASHSEED=0`.

## FUTURO
- Decidir si el vocabulario dcterms falta y, en ese caso, enviar el pedido al desk de kimun.
- Un nodo de commit producirá el sha de `repo-kimun-plugin-specir:<sha>`.
- Un humano o un nodo de deskops crea el `MaterializationContractDoc`.
- Un humano decide la política de cierre cuando la suite de specIR no se ejecuta desde el plugin.
