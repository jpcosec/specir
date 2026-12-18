# Lo extraído en kimun

## Por qué

M2 (`desk/drawer/plans/modelo-coherente/m2-lo-esencial.md`) pide que lo extraído no se versione. Los readers de
kimun-plugin-specir solo ven los archivos que git lista, pero kimun carga los `.clj` de `kimun/` aunque git los
ignore (`m2c-borrador.md`, "Respuesta (2026-12-18)"). Por eso lo extraído vive como declaraciones.

## Qué escribe

`specir extract kimun --store DIR --project DIR [--commit SHA]` (en código, `declare_extracted(store, project, *, commit=None) -> Report`):

- lee el store (`specir/extracted`, `specir/anchors`, `.sldb/store.yaml`) con los readers, sobre una copia temporal bajo git;
- declara las proposiciones, sin repetir, en `<project>/kimun/specir/extraido.clj` (contexto `specir.extraido`), todo en un solo `(do ...)`;
- declara la pasada: `extraction-<sha12>` es un `prov/Activity` con `dcterms/identifier` `<repo>@<sha>`, y cada sujeto tiene `prov/wasGeneratedBy` hacia ella;
- agrega la ruta del archivo al `.gitignore` del proyecto.

El archivo se regenera entero en cada pasada (se borra y kimun lo crea de nuevo); nunca se edita a mano. Lo que no se puede escribir como forma queda en `Report.pending`.

## Lo que falta

`specir impact` todavía lee el store hasta M2c-2. `scripts/migrate.sh` queda como herramienta de M7.
