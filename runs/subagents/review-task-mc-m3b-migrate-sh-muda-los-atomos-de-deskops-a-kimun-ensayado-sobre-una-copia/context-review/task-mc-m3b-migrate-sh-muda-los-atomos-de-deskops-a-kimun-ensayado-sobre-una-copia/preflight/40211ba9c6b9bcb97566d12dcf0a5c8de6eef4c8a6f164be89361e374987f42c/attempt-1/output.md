## REFORMULACION

- **Propósito:** ensayar una migración que declara en kimun los átomos de conocimiento de deskops según `m3-grupos.yaml`, sin tocar specIR real ni deskops.
- **Resultado:** `scripts/migrate.sh`, `docs/modelo/migrate.md` y `tests/test_migrate.py` creados y en verde; un ensayo sobre un proyecto kimun en `/tmp`, con log e informe en `runs/repro/`.
- **Repo:** specir. Lee deskops y escribe solo en `/tmp` y `runs/repro/`.
- **Límites:** no migra specIR real, no borra átomos, no toca kimun-plugin-specir y empieza solo con M3a cerrada.

## AMBIGUEDADES

1. "Los átomos de \"de_proceso\" no se mudan": la tabla no nombra la clave de grupo de proceso ni cómo identificarla en `m3-grupos.yaml`. Obligaría a inventar el criterio de filtrado.
2. "los 27 dudosos con su segundo grupo": no se define qué convierte a un átomo en dudoso ni si se muda en su primer grupo. Obligaría a inventar el criterio y su estado.
3. "En un AtomAdrDoc, su contexto y sus consecuencias": la tabla no menciona `AtomAdrDoc` ni cómo detectar un ADR ("en un ADR, sus campos"). Obligaría a inventar la clase y el mapeo de campos.
4. "kimun declare add --to kimun/specir/conocimiento.clj": no dice a qué raíz es relativa la ruta ni qué binario kimun usa el script por defecto. Validation fija `KIMUN_BIN`, pero el script no.
5. "tests/test_plugin.py de kimun-plugin-specir (_lock con onto)": pide replicar un armado de otro repo, que está fuera de scope ("tocar kimun-plugin-specir"). No queda claro si solo se puede leer ni cómo se reproduce `_lock`.
6. "cuenta 162 menos los no mudados": no dice si los de proceso y los dudosos cuentan como no mudados ni si los 162 incluyen los de proceso. Obligaría a fijar la fórmula esperada.
7. "<sha del checkout>": no dice qué hacer si el checkout de deskops tiene cambios sin commit, lo que deja el `@sha` sin valor claro.

## DRY-RUN

Hipotético, sin ejecutar nada:

- **Lecturas:** `desk/drawer/plans/modelo-coherente/m3-grupos.yaml`, `desk/atoms/**/<id>.md` del checkout de deskops, `tests/test_plugin.py` de kimun-plugin-specir y el estado de M3a.
- **Cambios previstos:** crear `scripts/migrate.sh`, `docs/modelo/migrate.md` y `tests/test_migrate.py`. En el ensayo, crear un proyecto kimun en `/tmp` y escribir `runs/repro/m3b-ensayo.log` y `runs/repro/m3b-informe.md`.
- **Dependencias:** M3a cerrada (clases Decision, Guideline, Term, Constraint, Capability), binario kimun y pytest.
- **Validaciones futuras:** `PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 KIMUN_BIN=... python -m pytest -q tests/test_migrate.py`; `kimun declare read` sin errores y con el conteo esperado; `git -C .../deskops status` idéntico antes y después.

## FUTURO

- M3a produce las clases destino.
- JP confirma la tabla grupo→clase, que hoy es supuesta.
- Una persona revisa los 27 dudosos.
- M3c corre la migración real tras el OK de JP.
- Las anclas y las personas (M1) deciden qué pasa a implementado.
