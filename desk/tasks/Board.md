---
sldb:
  by: agent
  at: '2026-12-17T14:30:28Z'
  authority: generated
  via: save_document_payload
# board-xxx
id: board-001
# Affected workspace or domain
scope: desk
# List of task-xxx paths
tasks: []
# List of pill-xxx paths
pills: []
# List of ritual-xxx paths
rituals:
- desk/rituals/phase.md
- desk/rituals/execution.md
- desk/rituals/testing.md
- desk/rituals/closeout.md
# DAG phases: id, tasks, integration
phases:
- id: mc-f0
  tasks: []
  integration:
    validation:
    - deskops doctor --root .
    - la suite completa de integrate.suite en robocop2 (ui T7)
    closing_commit: null
- id: mc-f1
  tasks: []
  integration:
    validation:
    - cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun
      python -m pytest -q tests
    - cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg
      check --lean
    closing_commit: null
- id: mc-f2
  tasks: []
  integration:
    validation:
    - cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun
      python -m pytest -q tests
    - cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg
      check --lean
    closing_commit: null
- id: mc-f3
  tasks: []
  integration:
    validation:
    - cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun
      python -m pytest -q tests
    - cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg
      check --lean
    closing_commit: null
- id: mc-f4
  tasks: []
  integration:
    validation:
    - cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun
      python -m pytest -q tests
    - cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg
      check --lean
    closing_commit: null
- id: mc-f5
  tasks: []
  integration:
    validation:
    - cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun
      python -m pytest -q tests
    - cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg
      check --lean
    closing_commit: null
# e.g., system:sldb
tags: []
---

# IR Board

## Purpose

_Explain what this board routes and why it exists._

Route the active execution set for IR.

## Notes

_Add short operational notes about the current routed set._

Estado al 2026-12-17: corre el plan modelo-coherente (desk/drawer/plans/modelo-coherente). Macrotareas M0 a M6; M0 y M1 tienen sus micro redactadas en las fases mc-f0 a mc-f5. Las micro de M2, M3 y M6 se redactan al cerrar mc-f5, y las de M4 y M5 cuando cierren sus dependencias: su contrato depende de lo que salga de M1. Revisor de deskops review: runtime-claude-haiku-revisor.

## Task Details

_Generated from the task references above._
