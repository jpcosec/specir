---
sldb:
  by: agent
  at: '2026-12-13T00:23:56Z'
  authority: generated
  via: create_document
id: task-specir-se-declara-como-paquete-de-sldb-packagedeclaration-entry-point-sldb-plugins-y-specir-install
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# specIR se declara como paquete de sldb: PackageDeclaration, entry point sldb.plugins y specir install sobre install_package

## Rationale

_Explain why this task exists or the business driver behind it._

sldb 6b0cb0e95 publicó el contrato de paquete (docs/architecture/packages.md): un paquete declara como dato sus modelos, predicados, carpetas, semillas y notaciones; sldb stores install-package lo instala y sldb mcp descubre su extensión por el entry point sldb.plugins. El commit dice que la migración de consumidores va en sus repos. specIR tiene hoy su propio instalador (specir install) y su extensión MCP se pasa con --extension.

## Goal

_Describe the concrete result this task must produce._

Que specIR exponga un PLUGIN con declaration (sus modelos, tipos de relación, reglas y vistas como semillas, y sus 12 notaciones) y mcp_extension, registrado en el entry point sldb.plugins, de modo que sldb stores install-package specir instale lo mismo que specir install y sldb mcp cargue la extensión sin --extension.

## Scope

_State what is in scope and what is out of scope._

Dentro: src/specir/plugin.py (o donde corresponda) con la declaración como dato; pyproject entry point; specir install pasa a llamar sldb.api.install_package con esa declaración (mismo resultado que hoy, mismo conteo present=169); pruebas: install-package en un store temporal deja lo mismo que specir install, una segunda instalación no cambia nada, y discover_extensions encuentra la extensión de specIR. Fuera: la composición de la pantalla del catálogo (surface todavía no define su formato); cambiar sldb (si falta algo en el contrato, nota).

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer sldb docs/architecture/packages.md, src/sldb/api/packages/ y tests/api/test_install_package.py en origin/main. Mapear lo que hoy hace src/specir/install.py a la declaración.

## Validation

_List the checks required before this task can close._

- pytest tests/test_install.py tests/test_mcp_extension.py y la prueba nueva

## Done When

_Name the observable condition that makes the task complete._

sldb stores install-package specir --apply en un store temporal deja los mismos documentos que specir install, idempotente, y sldb mcp descubre la extensión de specIR por entry point.
