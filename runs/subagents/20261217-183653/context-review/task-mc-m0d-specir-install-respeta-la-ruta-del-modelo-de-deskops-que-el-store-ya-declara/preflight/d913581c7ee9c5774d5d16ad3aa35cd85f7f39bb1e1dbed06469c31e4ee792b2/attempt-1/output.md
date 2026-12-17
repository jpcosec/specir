REFORMULACION
- Propósito: que `python -m specir.install` funcione en un store que declara `MaterializationContractDoc` con `deskops.core.models` o con `deskops.models`, sin cambiar la ruta que el store ya declara.
- Resultado: ambas rutas se instalan sin conflicto y el store conserva la suya. Se modifican `src/specir/install.py` y `tests/test_install.py`.
- Repo: specir (`/home/jp/proyectos/SLDB_1/specir`).
- Límites: no cambiar la ruta declarada por un store, ni otros modelos, ni sldb. Validación: `PYTHONHASHSEED=0 python -m pytest -q tests/test_install.py tests/test_package_declaration.py`.

AMBIGUEDADES
1. "Cambiar solo la constante rompe los stores que usan la vieja (al menos diez, entre ellos el de specIR)." No indica qué stores son, ni si el de specIR es el que ejecuta la tarea; para verificar hay que inventar la lista.
2. "reemplazar esa referencia en la declaración del paquete por la del store antes de llamar a install_package." No dice cómo se construye la declaración del paquete ni qué campo se reemplaza; obliga a inventar la estructura de `install()`.
3. "La declaración del store se lee con sldb.api.load_store_declaration." No especifica la firma ni el formato del valor devuelto; obliga a suponerlo.
4. "Cualquier otra ruta sigue siendo un conflicto: puede ser otra clase." No aclara qué hacer con el conflicto (error, mensaje, aborto); obliga a elegir el comportamiento.
5. "La reproducción está en runs/repro/instalar-ruta-vieja.log." El archivo no se incluye en el input; no se puede leer ni contrastar desde aquí.

DRY-RUN
- Lecturas previstas: `src/specir/install.py` (constantes `SLDB_MODELS`, función `install()`), `tests/test_install.py`, `tests/test_package_declaration.py`, y el log de reproducción mencionado.
- Cambios previstos: (a) en `SLDB_MODELS`, apuntar `MaterializationContractDoc` a `deskops.core.models`; (b) en `install()`, leer la declaración del store, sustituir la ruta antigua `deskops.models` por la del store antes de `install_package`, y dejar cualquier otra ruta como conflicto; (c) añadir dos tests, uno por ruta, que comprueben que la ruta del store no cambia.
- Dependencias: `sldb.api.load_store_declaration` y `install_package`; el paquete deskops con ambas rutas disponibles.
- Validaciones futuras: ejecutar el comando de validación indicado y comprobar que ambos tests pasan y que la ruta del store queda igual tras instalar.

FUTURO
- Decidir qué stores se consideran afectados para la verificación de los "al menos diez" stores.
- Confirmar la firma de `load_store_declaration` y de la declaración del paquete antes de implementar.
- Decidir el comportamiento exacto ante un conflicto con otra clase (error vs. aviso).
