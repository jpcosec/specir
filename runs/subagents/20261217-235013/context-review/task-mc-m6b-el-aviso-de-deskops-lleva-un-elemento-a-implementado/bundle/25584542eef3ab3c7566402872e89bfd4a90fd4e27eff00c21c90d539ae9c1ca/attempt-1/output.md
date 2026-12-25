REFORMULACION
- Propósito: probar el camino completo desde una nota de deskops "implementa: <id>" hasta el estado del elemento en kimun: si cumple, pasa a implementado; si no, queda en por-implementar.
- Resultado: un test nuevo, test_a_deskops_notice_takes_an_element_to_implemented, en tests/test_plugin.py, con dos elementos (op-ok y op-bad) y sus pasos según el pill.
- Repo: kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR).
- Límites: solo se edita tests/test_plugin.py; no se tocan el código de deskops, la guarda SHACL pedida a kimun (nota 20261217-204624) ni tests/test_kimun_plugin_suite.py, que solo se ejecuta.

AMBIGUEDADES
1. "la guarda SHACL que se le pidió a kimun (nota 20261217-204624 en el inbox de kimun)": el pill dice que cuando kimun tenga esa guarda, los pasos 3 y 4 cambian a la negativa de kimun next. No se indica si ya existe; el test asume el flujo actual con doctor y reopen. Obligaría a inventar si la guarda ya está activa.
2. "kimun next <id> --advance --event implement" con op-bad: el TaskDoc pide que op-bad reciba primero implement y luego reopen, pero no dice si el segundo paso debe ser exactamente tras la violación o también cuando el doctor no la encuentre. Obligaría a inventar la rama de error.
3. "PostViewSet.publish" y "PostViewSet.archive" con "un docstring de una línea": no se fija el texto de los docstrings ni el contenido de blog/views.py más allá de la clase. Obligaría a inventar el fixture.
4. "ev-1 es una Evidence": no se indica su forma concreta (tipo, campos). Se apoya en "la sintaxis de los tests de M1c a M1e", que no se ha leído aquí. Obligaría a inventarla.
5. "la sintaxis de domain.clj ... es la de los tests de M1c a M1e que ya están en tests/test_plugin.py": ese archivo no se incluye en el input; no puedo confirmarla.

DRY-RUN (hipotético, sin ejecutar)
- Lecturas previstas: tests/test_plugin.py (helpers _declared_workspace, _commit, _ok, _shape_findings y test de M1e), y el pill de procedimiento.
- Cambios previstos: añadir test_a_deskops_notice_takes_an_element_to_implemented que crea blog/views.py, declara op-ok (implemented-by + evidenced-by) y op-bad (solo implemented-by), hace commit y guarda el sha.
- Flujo por elemento: kimun declare anchors --since <sha>; escribir verified-at y commit; kimun next <id> --advance --event implement; _shape_findings; si hay violación con doc = id, kimun next <id> --advance --event reopen.
- Aserciones previstas: kimun next op-ok → specir.onto/implementado; kimun next op-bad → specir.onto/por-implementar tras la violación specir.onto/AnchorVerifiedIsProven.
- Dependencias: binario kimun en /home/jp/proyectos/kimun/bin/kimun, git, Python con pytest.
- Validaciones futuras: los dos comandos de la sección Validation del TaskDoc.

FUTURO
- Decidir si la guarda SHACL de kimun (nota 20261217-204624) ya está disponible, lo que cambia el paso de doctor y reopen (lo decide una persona o kimun).
- Que un ejecutor futuro escriba el test y corra la validación.
- Que deskops envíe la nota "implementa: <id>" real y que se ejecute message ack tras el resultado.
