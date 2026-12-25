# INFORME — mc M1c: el estado de un elemento del spec

## Qué cambié

- `packages/specir/onto/src/specir/onto.clj`
  - Añadido `[vocab.scxml :as scxml]` al `:require`.
  - `(relation spec-status "Where the element is in its life." {:kind :object})`.
  - Conceptos de `SpecStatus` (`skos/ConceptScheme`): `por-implementar`, `implementado` y `retirado`, cada uno `skos/Concept` con `skos/inScheme` a `specir.onto/SpecStatus`.
  - Máquina `specir.onto/SpecLifecycle` (`scxml/scxml`), con `sh/targetClass` a `SpecElement`, `sh/path` a `spec-status`, `scxml/datamodel "datalog"`, `scxml/initial` en `por-implementar`, estados `por-implementar` e `implementado`, y final `retirado`.
  - Cuatro transiciones (3 hechos cada una): `t-implement` (`por-implementar` → `implementado`, evento `implement`), `t-reopen` (`implementado` → `por-implementar`, evento `reopen`), `t-retire-declared` (`por-implementar` → `retirado`, evento `retire`) y `t-retire-implemented` (`implementado` → `retirado`, evento `retire`).
  - Forma `SpecStatusIsKnown` sobre `SpecElement`: `sh/path spec-status`, `sh/maxCount 1`, `sh/in` con los tres conceptos (queda como Violation por defecto).
  - Forma `DeclaredElementHasAStatus` sobre `SpecElement`: `sh/severity sh/Warning` y `sh/or [IsNotDeclared HasAStatus]`.
  - Forma con nombre `IsNotDeclared` (sin `targetClass`): `sh/path origen` con `sh/in ["observado" "derivado" "inferido"]`.
  - Forma con nombre `HasAStatus`: `sh/path spec-status` con `sh/minCount 1`.
- `packages/specir/onto/pkg.edn`
  - Añadido `scxml "1.0.0"` a `:requires`.
  - Añadidas `SpecStatusIsKnown`, `DeclaredElementHasAStatus`, `IsNotDeclared` y `HasAStatus` a `:provides :shapes`.
  - `:sha256` actualizado con `python3 scripts/refresh_manifests.py`.
- `tests/test_plugin.py`
  - Test nuevo `test_a_spec_element_has_a_state` con `_declared_workspace` y `_shape_findings`: `kimun next op-ok` sobre `por-implementar` ofrece `implement`; `--advance --event implement` lo deja `implementado`; `op-bad` con estado `inventado` es Violation de `SpecStatusIsKnown`; `op-nostatus` (con `origen` `declarado` y sin estado) es Warning de `DeclaredElementHasAStatus`.

### Nota sobre las formas

En `pySHACL` una forma tipada `sh:NodeShape` no puede llevar `sh:path` directamente
(`ShapeLoadError: A shape defined as a NodeShape cannot be the subject of a 'sh:path' predicate`).
Por eso `SpecStatusIsKnown`, `IsNotDeclared` y `HasAStatus` se escribieron con la restricción de
propiedad dentro de `sh/property [{sh/path ...}]`, igual que las demás formas existentes de
`onto.clj`; la semántica pedida es la misma.

## Comandos corridos y su resultado

### `python3 scripts/refresh_manifests.py`

Ejecutado sin salida (actualizó `:sha256` en `pkg.edn`).

### `KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py -k "test_a_spec_element_has_a_state"`

```
/home/jp/anaconda3/lib/python3.13/site-packages/pytest_asyncio/plugin.py:252: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture caching scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to function scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session"

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
.                                                                        [100%]
1 passed, 4 deselected in 49.20s
EXIT=0
```

### `KIMUN_NO_RESIDENT=1 /home/jp/proyectos/kimun/bin/kimun pkg check --lean`

```
{
  "ok" : true,
  "command" : "pkg check",
  ... (JSON completo con "findings": [], "warnings": [])
  "warnings" : [ ]
}
EXIT=0
```

(La salida completa es un JSON extenso; las claves relevantes son `"ok": true` y `"warnings": []`, sin findings.)

## Sin commit

No se hizo commit, siguiendo la instrucción de "Cómo trabajar acá".
