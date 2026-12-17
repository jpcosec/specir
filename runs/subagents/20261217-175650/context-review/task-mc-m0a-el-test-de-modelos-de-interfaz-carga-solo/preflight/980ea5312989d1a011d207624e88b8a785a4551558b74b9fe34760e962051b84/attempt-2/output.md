REFORMULACION
- Propósito: que el test tests/ux/test_interface_models.py pase al ejecutarse de forma aislada.
- Resultado: el comando `PYTHONHASHSEED=0 python -m pytest -q tests/ux/test_interface_models.py` termina en verde sin depender de que otro test haya cargado antes la ruta de `tests/extract`.
- Repo: specir (ruta de trabajo /home/jp/proyectos/SLDB_1/specir).
- Límites: solo se toca tests/ux/test_interface_models.py. Fuera quedan src/, los demás tests y cualquier cambio en lo que el test comprueba. No se simulan datos ni se fabrica nada.

AMBIGUEDADES
1. "Antes de editar, correr el comando de Validation y guardar su salida completa en runs/repro/mc-m0a.log": el input no indica si el directorio runs/repro existe ni si debe crearse; obligaría a inventar esa estructura.
2. "poner sys.path.insert(0, str(Path(__file__).resolve().parents[1] / \"extract\"))": el input no dice si `tests/extract` contiene `extraction.py` como módulo importable directamente o si se requiere `__init__.py`; el texto solo afirma "tests/extract/extraction.py".
3. "Otros tests ya lo hacen así, por ejemplo tests/notations/test_ifml_notation.py": el input no indica el patrón exacto usado allí; obligaría a inferir si la inserción es idéntica o varía.
4. "Causa, ya comprobada": el input afirma la causa sin adjuntar la salida; el ejecutor debe reproducirla en el paso 1 antes de confiar en ella.

DRY-RUN
- Lecturas: tests/ux/test_interface_models.py, tests/extract/extraction.py, tests/notations/test_ifml_notation.py (referencia de patrón), desk/drawer/plans/modelo-coherente/README.md.
- Cambios previstos: en tests/ux/test_interface_models.py, añadir imports de sys y Path y una línea sys.path.insert(0, …/"extract") antes de `from extraction import rules_findings`. Además, crear runs/repro/mc-m0a.log con la salida del primer intento fallido.
- Dependencias: ninguna declarada en depends_on; la tarea depende de que tests/extract exista tal como se describe.
- Validaciones futuras: (a) el primer run debe fallar con ModuleNotFoundError: No module named 'extraction'; (b) tras el cambio, el mismo comando debe pasar corrido solo.
- Nota: este dry-run es hipotético; no se ejecutó nada.

FUTURO
- Un humano debe decidir si la solución por sys.path es aceptable frente a alternativas como conftest.py o un paquete instalable.
- Otro nodo debe ejecutar la reproducción y la validación real.
- Un humano debe confirmar que el campo `summary` vacío y `status: draft` se actualizarán antes de cerrar la tarea.
