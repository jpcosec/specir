# M2c: sacar lo extraído de git (borrador, 2026-12-18)

Lo que dice el plan (`m2-lo-esencial.md`, "Dónde vive lo extraído"): lo extraído vive en una carpeta de kimun que
git ignora y se regenera con una pasada de los extractores. Lo que una persona declara sobre un elemento extraído
(estado, evidencia, aceptación) va en el spec versionado y apunta al término, que es estable entre pasadas
(clase + ancla).

## Hoy

- Los extractores escriben documentos de sldb en `specir/extracted/` y `specir/anchors/` del proyecto analizado
  (`extract/plan.py:DOCUMENT_DIR`, `ANCHOR_DIR`). specIR no tiene nada de eso versionado en su propio repo; sí los
  proyectos que analiza y los fixtures de las pruebas.
- Los readers de kimun-plugin-specir leen la lista de archivos de git (`files` del reading). Un archivo que git
  ignora no existe para ellos.

## El choque

Si `specir/extracted/` pasa a `.gitignore` sin más, kimun deja de leer lo extraído y el veredicto cambia. Hay dos
salidas; la segunda es la que el plan ya decidió y la que encaja con M7:

1. Ignorar la carpeta y pedirle a kimun que un reading pueda leer también archivos ignorados que se declaren como
   generados (nota a kimun).
2. Que la pasada de extracción escriba declaraciones de kimun en una carpeta generada (no documentos de sldb),
   con `prov/wasGeneratedBy` hacia la pasada (una `prov/Activity` con su commit), como decidió M2 con el W3C.
   Es la misma forma que ya produce `migrate.sh --spec` a partir de los readers: robar eso, no inventar otra.

## Para redactar la tarea

- Depende de M2b (anclas en su propio campo; sin eso el término no es estable).
- Confirmar con kimun cómo trata un archivo generado e ignorado por git antes de elegir 1 o 2.
- Done When debe incluir: el veredicto de shapes sobre el blog es el mismo antes y después, y `git status` del
  proyecto analizado no muestra lo extraído tras una pasada.

## Verificado (2026-12-18)

`kimun/components/ops/src/kimun/ops/workspace.cljc:35` (`file-scope`): los candidatos de los readers son
`git ls-files`, así que un archivo ignorado no lo lee ningún reader. Falta saber si los `.clj` de declaraciones
bajo `kimun/` siguen la misma regla; se preguntó a kimun por su inbox (nota "Cómo lee kimun algo generado que git
ignora"). M2c no se redacta hasta tener la respuesta.

## Respuesta (2026-12-18, leída del código de kimun y comprobada)

kimun carga los `.clj` de declaraciones bajo `kimun/` con un glob del sistema de archivos
(`components/ops/src/kimun/ops/declare.cljc`, `project-files` y `all-project-items`), no con git: solo los readers usan
`git ls-files`. Comprobado en un proyecto temporal: con `kimun/specir/extraido.clj` en `.gitignore`, `declare read` lo carga
y muestra sus proposiciones. Por lo tanto vale la salida 2, y no hace falta pedirle nada a kimun.

M2c se parte en dos micros:
- **M2c-1.** La pasada de extracción deja lo extraído como declaraciones de kimun en `kimun/specir/extraido.clj`, ignorado por
  git, con `prov/wasGeneratedBy` hacia la pasada. Roba la mecánica de `migrate.sh --spec`: extraer a un directorio temporal bajo
  git, `declare read`, y declarar las `read-propositions`. El veredicto de shapes es el mismo que con los readers sobre el store.
- **M2c-2.** `specir impact` lee los nodos y sus anclas de esas declaraciones y no del store de sldb, y da lo mismo que antes. Ahí
  se va el respaldo por `description` que dejó M2b.
