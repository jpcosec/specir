---
sldb:
  by: agent
  at: '2026-12-13T06:28:06Z'
  authority: generated
  via: create_document
id: task-el-extract-de-django-usa-el-target-resuelto-de-sldb-para-los-foreignkey-simbolicos-settings-auth-use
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

# el extract de Django usa el target resuelto de sldb para los ForeignKey simbólicos (settings.AUTH_USER_MODEL, import, self)

## Rationale

_Explain why this task exists or the business driver behind it._

sldb 79090d023: los facts de ForeignKey/OneToOneField/ManyToManyField traen attrs con target resuelto (app.Model, referencia directa, import, self, settings.AUTH_USER_MODEL con su literal en settings.py) y status resolved/unresolved con via. specIR (src/specir/extract/django_drf.py, _relational_target) hoy salta los destinos simbólicos con una advertencia que pide a sldb ese hecho.

## Goal

_Describe the concrete result this task must produce._

Que el extract arme la arista relates_to hacia la entidad que sldb resuelve, y que lo unresolved quede como advertencia con su via.

## Scope

_State what is in scope and what is out of scope._

Dentro: _relational_target y la advertencia en django_drf.py; pruebas sintéticas con un proyecto Django mínimo (AUTH_USER_MODEL en settings.py, import, self, cadena app.Model). Fuera: cambiar los facts de sldb.

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer en origin/main de sldb 79090d023 la forma de los attrs (target, status, via) y su test en tests/code.

## Validation

_List the checks required before this task can close._

- pytest tests/extract/test_django_drf.py

## Done When

_Name the observable condition that makes the task complete._

En un proyecto Django sintético, un ForeignKey a settings.AUTH_USER_MODEL, uno a self y uno importado producen su arista relates_to hacia la entidad correcta; uno no resoluble queda como advertencia con su via y sin arista.
