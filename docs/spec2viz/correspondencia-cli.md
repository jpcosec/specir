# Correspondencia de la CLI de spec2viz con specIR y sldb

Tabla comando por comando de la CLI de spec2viz (revisión `2de1056`, filas SV-K de
`docs/spec2viz/matriz-de-cobertura.md`) con su equivalente. La escribe IR13d.

Regla (JP, 2026-11-15): lo genérico es de sldb y specIR es la capa visual y el mapeo de dominio. Si un
comando de spec2viz lo cubre un comando de sldb, specIR **no** lo duplica: el equivalente es el comando de
sldb y se usa directamente. specIR no envuelve la CLI ni la API de sldb.

- Comando de specIR: `specir` (script del paquete, `specir.cli:main`; también `python -m specir.cli`).
- Comando de sldb: `sldb` (paquete `structuredLanguageDB`, dependencia de specIR).
- La columna «Equivalente» se lee como código: `tests/visual/test_cli.py` extrae cada comando de esa columna
  y lo invoca con `--help` (los de sldb, como proceso aparte), y comprueba que cada opción nombrada aparece
  en la ayuda. Las funciones de la API de sldb (sin comando en sldb todavía) se invocan sobre una builtin.
- La prueba también comprueba que la primera columna cubre exactamente el árbol de comandos de spec2viz.

| ID | Comando de spec2viz | Modo | Equivalente | Prueba que lo invoca |
|---|---|---|---|---|
| SV-K30 | `spec2viz --help` | migrar tal cual | `specir --help` | test_help_mentions_taxonomy_groups_and_renderers |
| SV-K01 | `spec2viz about` | migrar tal cual | `specir about` | test_about_names_the_commands_of_specir_and_sldb |
| SV-K02 | `spec2viz build` | retirar | `specir catalog export --config --store --out` | test_catalog_export_cli (la página del catálogo se retiró: surface monta la composición y export la publica como sitio estático) |
| SV-K03 | `spec2viz catalog` | migrar tal cual | `specir catalog` | test_help_mentions_taxonomy_groups_and_renderers |
| SV-K04 | `spec2viz catalog build` | retirar | `specir catalog export --config --store --out` | test_catalog_export_cli |
| SV-K05 | `spec2viz catalog schema` | migrar tal cual | `specir catalog schema` | test_catalog_schema_stdout |
| SV-K06 | `spec2viz catalog serve` | reemplazar | `sldb serve --store --cors` | test_every_equivalent_of_the_table_answers_its_help (las anotaciones de la página se retiraron con ella; no quedaban anotaciones guardadas en ningún store) |
| SV-K07 | `spec2viz catalog sync` | migrado a sldb | `sldb notations sync --catalog` | test_every_equivalent_of_the_table_answers_its_help; paridad en test_catalog_parity.py (IR13b) |
| SV-K08 | `spec2viz catalog validate` | migrado a sldb | `sldb notations sync --catalog --check` | test_every_equivalent_of_the_table_answers_its_help; paridad en test_catalog_parity.py (IR13b) |
| SV-K09 | `spec2viz diagram` | migrar tal cual | `specir diagram` | test_help_mentions_taxonomy_groups_and_renderers |
| SV-K10 | `spec2viz diagram from-graph` | migrado a sldb | `sldb notations from-graph --snapshot --store` | test_every_equivalent_of_the_table_answers_its_help; paridad en test_sync_generation_parity.py (IR13a) |
| SV-K11 | `spec2viz diagram generate` | migrado a sldb | `sldb notations from-graph --python --output` | test_every_equivalent_of_the_table_answers_its_help; paridad en test_sync_generation_parity.py (IR13a) |
| SV-K12 | `spec2viz diagram lint` | migrar tal cual | `specir diagram lint` | test_lint_alias_matches_diagram_lint; casos en test_lint_mermaid.py (IR12) |
| SV-K13 | `spec2viz diagram render` | migrar tal cual | `specir diagram render --renderer --backend --out` | test_render_* de test_render_commands.py (IR12) |
| SV-K14 | `spec2viz diagram schema` | migrar tal cual | `specir diagram schema --type --out` | test_schema.py (IR12) |
| SV-K15 | `spec2viz diagram sync` | migrado a sldb | `sldb notations sync --spec --notation --strict` | test_every_equivalent_of_the_table_answers_its_help; paridad en test_sync_generation_parity.py (IR13a) |
| SV-K16 | `spec2viz diagram validate` | usar sldb directamente | `sldb notations validate --json --store` | test_every_equivalent_of_the_table_answers_its_help; test_specir_defines_no_validate_command (ver la decisión de abajo) |
| SV-K17 | `spec2viz lint` | migrar tal cual | `specir lint` | test_lint_alias_matches_diagram_lint |
| SV-K18 | `spec2viz notation` | usar sldb directamente | `sldb notations` | test_every_equivalent_of_the_table_answers_its_help |
| SV-K19 | `spec2viz notation list` | usar sldb directamente | `sldb notations list` | test_every_equivalent_of_the_table_answers_its_help |
| SV-K20 | `spec2viz notation sync` | usar sldb directamente | `sldb notations sync --notation` | test_every_equivalent_of_the_table_answers_its_help |
| SV-K21 | `spec2viz notation validate` | usar sldb directamente | `sldb notations validate --json --store` | test_every_equivalent_of_the_table_answers_its_help |
| SV-K22 | `spec2viz notation view` | usar sldb directamente | `sldb notations view --store` | test_every_equivalent_of_the_table_answers_its_help |
| SV-K23 | `spec2viz palette` | usar sldb directamente | `sldb notations` | test_every_equivalent_of_the_table_answers_its_help |
| SV-K24 | `spec2viz palette list` | usar sldb directamente | `sldb notations list` | test_every_equivalent_of_the_table_answers_its_help |
| SV-K25 | `spec2viz palette sync` | usar sldb directamente | `sldb notations sync --palette` | test_every_equivalent_of_the_table_answers_its_help |
| SV-K26 | `spec2viz palette validate` | usar sldb directamente | `sldb notations validate --json --store` | test_every_equivalent_of_the_table_answers_its_help |
| SV-K27 | `spec2viz render` | migrar tal cual | `specir render --renderer --backend --out` | test_render_* (alias) de test_cli.py |
| SV-K28 | `spec2viz schema` | migrar tal cual | `specir schema --type --out` | test_schema_stdout, test_schema_outfile, test_schema_diagram_store_stdout, test_schema_invalid_type_fails |
| SV-K29 | `spec2viz validate` | usar sldb directamente | `sldb notations validate --json --store` | test_specir_defines_no_validate_command |

## La página del catálogo, retirada (`catalog build`)

`specir catalog build` (y su alias `specir build`) ya no existen, con sus opciones
`--base-dir`, `--atoms-dir`, `--atoms-tag`, `--strict-atoms`, `--annotations`, `--sldb-url` y
`--annotations-doc`, ni `CatalogAnnotationsDoc` ni la página HTML de the former catalog page package.
El catálogo se ve en surface, que monta la composición que `specir catalog compose` escribe en
el store, y se publica como sitio HTML estático con `specir catalog export --config <vistas.yml>
--store <.sldb> --out <dir>` (compone y exporta con `sldb.api.export_static_site`). No había
anotaciones guardadas en ningún store que migrar (comprobado el 2026-12-14); las del
`localStorage` de cada navegador quedan en cada navegador.

## Decisión sobre SV-K16 y SV-K29 (validar un spec por CLI)

- La lógica es de sldb (`load_spec` y `validate_spec` de `sldb.api.notations`, D3). Desde el 2026-11-21
  sldb tiene el comando: `sldb notations validate <nombre|ruta> [--json] [--store S]` valida un spec, una
  notación o una paleta (hallazgos `notations/<tipo>-invalid`; sale 1 con algún error). Cubre también
  SV-K21 y SV-K26.
- `sldb validate` no lo cubre: valida un documento o unos datos contra un modelo.
- Decisión (IR13k): `specir diagram validate` y el alias `specir validate` se retiraron de specIR
  (test_specir_defines_no_validate_command). La cabecera de procedencia de las proyecciones nombra
  `sldb notations validate` y estas filas pasan a «usar sldb directamente».
