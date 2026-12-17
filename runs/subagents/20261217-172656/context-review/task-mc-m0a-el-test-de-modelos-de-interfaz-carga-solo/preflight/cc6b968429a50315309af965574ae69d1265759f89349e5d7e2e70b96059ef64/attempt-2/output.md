**Conclusión**
El preflight identifica que el `Implementation Path` es técnicamente inconsistente con el principio "Sin datos fabricados" y presenta ambigüedades en la ejecución de evidencia.

**Ambigüedades y Riesgos**
- **Riesgo de "Datos Fabricados" (Bloqueo Potencial):**
  - Input: *"Sin mocks ni datos fabricados, detenerse ante un bloqueo"*.
  - Input: *"Agregar sys.path.insert... antes de from extraction import rules_findings"*.
  - Riesgo: Si la falta de `rules_findings` indica una dependencia funcional crítica y no solo estructural, el parche de `sys.path` podría considerarse "encubrir" un error de diseño o requerir datos de prueba no especificados.
- **Ambigüedad en "Solo correr el comando":**
  - Input: *"Correr el comando de Validation y guardar su salida"*.
  - Input: *"No ejecutes nada"* (en la instrucción del preflight, aunque esto aplica a la fase de preflight, el path pide ejecutar algo para evidencia).
  - Conflicto: El `Implementation Path` pide ejecutar el test fallido *antes* del cambio para obtener la evidencia de "reproduction". Esto viola la regla implícita de no ejecutar código no validado o requiere simular la salida.
- **Ruta de Archivo:**
  - Input: `"tests/extract/extraction.py"`.
  - Input: `from extraction import rules_findings`.
  - Ambigüedad: Si `tests/extract/__init__.py` no exporta `rules_findings` correctamente, `sys.path.insert` podría no resolver la importación como se espera si la estructura de paquetes no es estándar.

**DRY-RUN (Simulación Mental)**
1. **Estado Actual:** Ejecutar `python -m pytest -q tests/ux/test_interface_models.py`.
   - **Resultado Esperado:** `ModuleNotFoundError: No module named 'extraction'`.
2. **Modificación:** Insertar `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "extract"))` en `tests/ux/test_interface_models.py`.
3. **Estado Modificado:** Ejecutar `python -m pytest -q tests/ux/test_interface_models.py`.
   - **Resultado Posible A:** Éxito si `extraction.py` es autosuficiente.
   - **Resultado Posible B:** Fallo de lógica interna si `rules_findings` requiere datos que no existen.
4. **Evidencia:** Guardar la salida del paso 1 en `runs/repro/mc-m0a.log`.

**Decisión del Preflight**
- **Rechazo/Requiere Aclaración:** El `Implementation Path` asume que el único problema es la ruta. Si el test requiere datos reales de `rules_findings`, la restricción "sin datos fabricados" bloquea la tarea hasta que se pruebe si el código carga sin ejecutarse realmente.
- **Acción:** Confirmar que `from extraction import rules_findings` es solo una importación de símbolo y no ejecuta código pesado o dependiente de datos al importar.
