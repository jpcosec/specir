## REFORMULACION

- **Propósito:** que la evidencia y lo que no se sabe sean elementos del grafo con identidad propia, para poder citar una evidencia desde varios hechos y cerrar un desconocido. Hoy son campos de texto.
- **Resultado:** clases `specir.onto/Evidence` y `specir.onto/Unknown` (subClassOf `prov/Entity`); relaciones `evidenced-by`, `unknown-about`, `unknown-status` y `resolved-by`; esquema `UnknownStatus` (abierto/resuelto); formas `UnknownIsComplete` y `ResolvedUnknownHasEvidence`; comando `kimun specir unknowns`; test nuevo y refresco de manifiestos.
- **Repo:** kimun-plugin-specir (`../../kimun-plugins/kimun-plugin-specir`), edición directa.
- **Límites:** no depender de REA ni migrar los campos de texto existentes. Solo se tocan `packages/specir/onto`, `packages/specir/cli` y `tests/test_plugin.py`.

## AMBIGUEDADES

1. "Los campos propios de Evidence salen de la tabla de docs/modelo/rea.md (la entrega M1a); lo de abajo no depende de ella" contradice "Fuera: depender de REA". La tabla no está en el input, así que el ejecutor tendría que inventar los campos de Evidence.
2. "sh/or [specir.onto/UnknownIsOpen specir.onto/UnknownHasAnAnswer]": esas dos formas no se definen. El paso 5 solo define `UnknownIsComplete`. Habría que inventar su contenido.
3. "Esquema SKOS ... igual que SpecStatus de M1c": el contenido de `SpecStatus` no está en el input.
4. "un comando ... copiado de capabilities" y "una consulta d-q que junta unknown-status igual a ... con unknown-about": ni el comando de `capabilities` ni la sintaxis de la consulta aparecen. Habría que inventar la consulta.
5. "uno resuelto sin resolved-by sale como shapes/Violation en kimun doctor": ninguna validación ejecuta `kimun doctor`, y el input no dice cómo construir el desconocido resuelto en el test ni las firmas de `_declared_workspace`, `_ok` y `_shape_findings`.

## DRY-RUN (hipotético, sin ejecutar)

- **Lecturas:** `onto.clj` y `pkg.edn`; `cli.clj` y el comando `capabilities`; helpers de `tests/test_plugin.py`; `docs/modelo/rea.md` y el esquema `SpecStatus` de M1c.
- **Cambios previstos:** pasos 1 a 7 en `onto.clj`, `pkg.edn` y `cli.clj`; test nuevo en `tests/test_plugin.py`; `python3 scripts/refresh_manifests.py`.
- **Dependencias:** `vocab/prov 1.0.0` disponible; campos de REA (M1a); `SpecStatus` (M1c).
- **Validaciones futuras:** pytest de `test_plugin.py` con `KIMUN_BIN`; `kimun pkg check --lean`; pytest de `tests/test_kimun_plugin_suite.py` con `PYTHONHASHSEED=0`. El caso de `kimun doctor` de Done When no tiene validación asociada.

## FUTURO

- Un humano debe decidir si el paso 1 espera a M1a o si los campos de Evidence se declaran sin REA.
- Otro nodo debe entregar los campos de REA y el contenido de `SpecStatus` de M1c.
- Commit, citado en references como `repo-kimun-plugin-specir:<sha>`, y `MaterializationContractDoc` con `deskops add materialization`.
- Confirmar que `vocab/prov 1.0.0` existe en el registro.
- Decidir si `kimun doctor` entra en Validation.
