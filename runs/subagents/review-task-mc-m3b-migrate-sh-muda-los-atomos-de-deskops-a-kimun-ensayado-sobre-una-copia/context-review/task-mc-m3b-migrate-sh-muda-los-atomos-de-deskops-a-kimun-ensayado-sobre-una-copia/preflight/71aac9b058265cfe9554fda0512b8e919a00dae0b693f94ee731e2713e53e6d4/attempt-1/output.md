**REFORMULACION**
- **Propósito:** poder ensayar la migración de los átomos de conocimiento de deskops a kimun sin tocar datos reales.
- **Resultado:** `scripts/migrate.sh` con su documentación y `tests/test_migrate.py`. El script lee `m3-grupos.yaml` y los átomos de deskops, declara cada átomo mudado con `kimun declare add` y escribe un informe en el proyecto destino. El ensayo real se hace sobre un proyecto kimun nuevo en /tmp.
- **Repo:** specir. deskops solo se lee. kimun-plugin-specir no se toca.
- **Límites:** no migra specIR real (M3c), no borra átomos, no escribe en el checkout de deskops. Empieza cuando M3a esté cerrada.

**AMBIGUEDADES**
1. "Tabla de grupos (supuesta mientras JP no la confirme)": obliga a usar una correspondencia grupo→clase no confirmada.
2. "Los átomos de 'de_proceso' no se mudan" y "No se mudan otro (12) ni no sé (3)": 162 − 147 = 15 cuadra solo si los de_proceso están fuera de esos 15 o no existen. No se dice, así que habría que inventar cómo entran en la cuenta.
3. "retirados_desde_el_inventario": no se indica si están dentro de los 162. Habría que decidir si se restan de la verificación.
4. "--lista desk/drawer/plans/modelo-coherente/m3-grupos.yaml": no se dice si la ruta es relativa a deskops o a specir.
5. "En un ADR… en los demás, (dcterms/description …)": no se aclara si un ADR también recibe dcterms/description desde "## Answer".
6. "Ensayo en una copia" frente a "sobre un proyecto kimun nuevo en /tmp" con deskops real: no está claro qué es la copia.
7. "<ruta del paquete onto>": no se define el valor para kimun.lock.edn en el test.
8. "cuenta 147 menos los no mudados": no se define qué cuenta `kimun declare read` ni en qué formato.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** m3-grupos.yaml; desk/atoms/**/<id>.md de deskops; `git rev-parse HEAD` de deskops; la forma de kimun.lock.edn en tests/test_plugin.py de kimun-plugin-specir.
- **Cambios previstos:** en specir, crear scripts/migrate.sh, docs/modelo/migrate.md, tests/test_migrate.py y runs/repro/m3b-ensayo.log con m3b-informe.md. En el proyecto /tmp: kimun.lock.edn, kimun/specir/conocimiento.clj y kimun/specir/migrate-informe.md.
- **Dependencias:** M3a cerrada (clases en kimun), binario $KIMUN_BIN o kimun del PATH, pytest.
- **Validaciones futuras:** `PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 KIMUN_BIN=… python -m pytest -q tests/test_migrate.py`; `kimun declare read` sin errores con el conteo esperado; `git -C deskops status` igual que antes del ensayo.

**FUTURO**
- JP confirma o corrige la tabla de grupos (decisión humana).
- Una persona revisa los 27 dudosos (decisión humana).
- M3c ejecuta la migración sobre specIR real tras el OK de JP.
- M3a produce las clases de kimun y M1 aporta anclas e implementación.
