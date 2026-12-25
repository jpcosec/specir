# Informe: specIR a la direccion canonica (paso 1-4 y 6; el 5 no se toco)

## Cambios por archivo
- src/specir: impact.py, mcp_extension.py, install.py, extract/{plan,write,openapi,routes,django_drf,dependencies,control_check}.py, ux/{graph,dictionary,matrix,contract}.py, visual/projections.py, visual/renderers/{view_common,view_d2,view_mermaid,view_plantuml,view_vega,view_class,view_activity,state_export_model}.py.
  Escritura: sldb.api.doc_node_id(f"{modelo}:{nombre}") (indicado por el coordinador a mitad de la tarea, en lugar de format_address(Address(...))). Lectura: sldb.api.normalize_address(...).model/.document (y format_address(normalize_address(x)) para canonicalizar los extremos de RelationDoc en ux/graph.py, ux/dictionary.py).
  openapi.py: el "id" del update pasa a ser el nombre del documento. src/specir/data/views.yaml: notation: st/NotationDoc/<n>.
- specir/ (ejemplo) 4 archivos y skills/use-specir/SKILL.md: Modelo:nombre -> st/Modelo/nombre.
- tests: 33+ archivos con las direcciones esperadas en forma canonica; helpers (extract/extraction.py etc.) leen con normalize_address.
- No se reescribieron source_id/target_id de RelationDoc en stores. kimun-plugin-specir intacto.

## Resultados
- Paso 1 (codigo original, copia en /tmp/pristine): runs/repro/ad08-antes.log -> 3 failed, 116 passed, 5 skipped (test_install::test_sldb_validates_and_lists_the_seeded_notation; test_mcp_extension::test_the_deskops_store_linked_is_the_synthetic_one; ...::test_no_store_linked_from_the_mounted_copy_leads_out_of_the_session_temp).
- Validacion 1 tras los cambios (-n 8, /tmp/addr-despues3.log): 3 failed, 116 passed, 5 skipped. Fallos: ux/test_interface_contract (KeyError de la clave del test), ux/test_interface_models (subject en forma vieja de sldb) -> corregidos y vueltos a correr solos: 9 passed (/tmp/addr-p.log); test_install::...notation sigue fallando igual que en el paso 1 (sldb notations list devuelve store_notations vacio; no es de esta tarea). Los 2 tests mcp que fallaban antes pasaron esta vez.
- No se corrio la suite completa ni tests/models, tests/visual, tests/notations (se les cambio las direcciones esperadas sin validarlos). Segundo comando de Validation (plugin) no corresponde: es del paso 5.

## Greps del Done When (src)
Primer grep devuelve solo las llamadas doc_node_id(f"Modelo:{nombre}") (routes.py:73, dependencies.py:109,118, projections.py:63, django_drf.py:74, openapi.py:77,81, matrix.py:173, control_check.py:107) y un docstring en ux/dictionary.py:13 que menciona la forma vieja a proposito. El segundo grep devuelve doc_node_id(f"{modelo}:{nombre}") en install.py:160, impact.py:58,213,253, write.py:155,167, openapi.py:105, plan.py:50, dictionary.py:46, graph.py:27. Es la forma que pidio el coordinador; ningun resultado es una direccion armada a mano con la forma vieja que se escriba al store, pero la letra del grep sigue encontrandolas.
