# M1d — Informe

## Cambios

### `packages/specir/onto/src/specir/onto.clj`
- Añadido `[vocab.prov :as prov]` al `:require`.
- Clases `specir.onto/Evidence` y `specir.onto/Unknown`, ambas `rdfs/subClassOf prov/Entity`.
- Relaciones `{:kind :object}`: `evidenced-by`, `unknown-about`, `unknown-status`, `resolved-by`.
- Esquema SKOS `specir.onto/UnknownStatus` con los conceptos `specir.onto/abierto` y `specir.onto/resuelto`.
- Formas SHACL:
  - `UnknownIsComplete` (`targetClass Unknown`): `unknown-about` min/max 1; `unknown-status` min/max 1 con `sh/in [abierto resuelto]`.
  - `ResolvedUnknownHasEvidence` (`targetClass Unknown`): `sh/or [UnknownIsOpen UnknownHasAnAnswer]`.
  - `UnknownIsOpen` (sin `targetClass`): `unknown-status` con `sh/in [abierto]`.
  - `UnknownHasAnAnswer` (sin `targetClass`): `resolved-by` con `sh/minCount 1`.

### `packages/specir/onto/pkg.edn`
- Añadido `vocab/prov "1.0.0"` a `:requires`.
- Añadidas las cuatro formas nuevas a `:provides :shapes`.

### `packages/specir/cli/src/specir/cli.clj`
- Añadido `(def-command specir unknowns ...)`, copiado de `capabilities`: consulta `d-q` que une `unknown-status` = `"specir.onto/abierto"` con `unknown-about` y devuelve `{:count n :unknowns [{:id u :about e}]}`.

### `packages/specir/cli/pkg.edn`
- Añadido `specir/unknowns` a `:provides :commands`.

### `tests/test_plugin.py`
- Nuevo test `test_unknowns_are_elements_of_the_graph` usando `_declared_workspace`, `_ok` y `_shape_findings`: comprueba que `kimun specir unknowns` muestra solo el desconocido abierto y que un `Unknown` resuelto sin `resolved-by` aparece como `shapes/Violation` (`specir.onto/ResolvedUnknownHasEvidence`) en `kimun doctor`.

### Manifiestos
- Ejecutado `python3 scripts/refresh_manifests.py` (actualiza `:sha256` de `onto/pkg.edn` y `cli/pkg.edn`).

## Comandos ejecutados y resultados

```
$ python3 scripts/refresh_manifests.py
(sin salida; actualiza packages/specir/cli/pkg.edn y packages/specir/onto/pkg.edn)
```

```
$ KIMUN_NO_RESIDENT=1 /home/jp/proyectos/kimun/bin/kimun pkg check --lean
... JSON ...
ok True
findings []
```

```
$ KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py -k "test_unknowns_are_elements_of_the_graph"
.                                                                        [100%]
1 passed, 5 deselected in 84.57s (0:01:24)
```

## Notas
- No se hizo commit (indicado en el encargo).
- No se corrió `tests/test_kimun_plugin_suite.py` ni la suite completa: la sección "Cómo trabajar acá" pide validar solo con el test nuevo y `pkg check --lean`.
- No se añadieron campos propios a `Evidence` (M1a/`docs/modelo/rea.md` todavía no existe).
