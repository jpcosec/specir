REFORMULACION
- Propósito: que `tests/ux/test_interface_models.py` deje de fallar al cargar cuando se ejecuta solo, porque no encuentra el módulo `extraction`.
- Resultado: el comando `PYTHONHASHSEED=0 python -m pytest -q tests/ux/test_interface_models.py` pasa sin que otro test se haya ejecutado antes.
- Repo: `specir` (directorio de trabajo `/home/jp/proyectos/SLDB_1/specir`).
- Límites: solo se toca `tests/ux/test_interface_models.py`. Fuera quedan `src/`, los demás tests y cualquier cambio en lo que el test comprueba. La vía prevista es añadir `tests/extract` a `sys.path` antes de importar `extraction`, como hace `tests/notations/test_ifml_notation.py:17`.

AMBIGUEDADES
1. "Agregar tests/extract a sys.path antes de importar extraction, igual que hace tests/notations/test_ifml_notation.py:17": el input no muestra el contenido de esa línea. Obligaría a inventar si la ruta se calcula con `Path(__file__)`, con una ruta relativa o de otra forma.
2. "La reproducción es correr el comando de Validation antes del cambio y guardar su salida": no indica dónde se guarda la salida ni en qué formato. Obligaría a inventar la ubicación del artefacto.
3. "El módulo vive en tests/extract y solo se encuentra si otro test lo agregó antes a sys.path": no dice si `tests/extract` contiene `extraction.py` o un paquete. Obligaría a inventar el tipo de import que debe funcionar.

DRY-RUN
- Lecturas previstas: `tests/ux/test_interface_models.py`, `tests/notations/test_ifml_notation.py` (línea 17) y la estructura de `tests/extract`.
- Cambios previstos: en `tests/ux/test_interface_models.py`, insertar antes del import de `extraction` la ruta de `tests/extract` en `sys.path`, calculada de forma independiente del directorio de ejecución.
- Dependencias: ninguna declarada (`depends_on: []`). Depende del archivo `tests/extract` existente.
- Validaciones futuras: ejecutar el comando de Validation antes del cambio (esperando el fallo `No module named extraction`) y después (esperando que pase), sin correr otros tests antes.

FUTURO
- Decidir si la salida de la reproducción previa se guarda como artefacto y dónde.
- Confirmar, al ejecutar, si `tests/extract` contiene un módulo o un paquete, y ajustar la ruta en consecuencia.
- Revisar si `tests/notations/test_ifml_notation.py` debería compartir un helper común de `sys.path`, decisión que corresponde a un humano y queda fuera de este alcance.
