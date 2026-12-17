REFORMULACION
- Propósito: que el test tests/ux/test_interface_models.py cargue y pase cuando se ejecuta solo, sin depender de que otro test haya agregado tests/extract a sys.path.
- Resultado: el comando `PYTHONHASHSEED=0 python -m pytest -q tests/ux/test_interface_models.py` termina en verde, y antes del cambio queda guardada la salida del fallo en runs/repro/mc-m0a.log.
- Repo: specir (/home/jp/proyectos/SLDB_1/specir).
- Límites: solo se modifica tests/ux/test_interface_models.py. Fuera quedan src/, los demás tests y cualquier cambio en lo que el test verifica.

AMBIGUEDADES
1. "guardar su salida en runs/repro/mc-m0a.log" — el input no indica si `runs/repro/` existe ni si el ejecutor debe crearlo; tampoco si la salida debe ser stdout, stderr o ambos. Obligaría a inventar la estructura de directorios y el formato del log.
2. "Es el mismo patrón de tests/notations/test_ifml_notation.py:17" — el input no transcribe esa línea. Obligaría a inventar si el patrón usa `parents[1]`, la misma ruta o un nombre distinto de variable.
3. "después de los imports de pytest y sldb" — el input no dice qué imports de sldb existen en el archivo ni en qué orden. Obligaría a adivinar la posición exacta de la inserción.
4. "Validation de ui T1" — el input no define T1 ni cuál es su relación con esta tarea. Obligaría a suponer si T1 es solo este comando o un conjunto de checks.
5. "deskops review record --kind reproduction" — el input no explica qué hace ese comando ni si el ejecutor debe correrlo. Obligaría a inventar si el log basta como evidencia o si falta registrarlo.

DRY-RUN (hipotético, sin ejecutar)
- Lecturas previstas: tests/ux/test_interface_models.py (imports y ubicación de `from extraction import rules_findings`); tests/notations/test_ifml_notation.py línea 17, como referencia del patrón; tests/extract/extraction.py, para confirmar que existe.
- Antes del cambio: correr `python -m pytest -q tests/ux/test_interface_models.py` y capturar la salida en runs/repro/mc-m0a.log (esto requiere crear runs/repro/ si no existe).
- Cambio previsto: insertar tras los imports `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "extract"))`, antes de `from extraction import rules_findings`. Requiere que `sys` y `Path` estén importados.
- Dependencias: el archivo tests/extract/extraction.py debe existir; pytest debe estar disponible.
- Validaciones futuras: `PYTHONHASHSEED=0 python -m pytest -q tests/ux/test_interface_models.py` pasa, corrido solo y sin otros tests previos.

FUTURO
- Ejecutar el cambio y la validación es trabajo de un ejecutor posterior.
- Registrar el log como evidencia con `deskops review record --kind reproduction` lo hace un nodo posterior o un humano.
- Decidir si T1 incluye más checks que este comando lo decide un humano.
