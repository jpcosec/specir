# Informe M6b

Test nuevo: test_a_deskops_notice_takes_an_element_to_implemented en tests/test_plugin.py (sin commit).
Resultado: `-k deskops_notice` -> 1 passed (85 s). No se corrio la suite completa ni test_kimun_plugin_suite.py.

- op-ok: declare anchors --since sha -> anchored; verified-at + commit; next --advance --event implement -> por-implementar -> implementado; sin violacion AnchorVerifiedIsProven; next -> specir.onto/implementado.
- op-bad (sin evidenced-by): anchored; implement -> implementado; doctor da shapes/Violation AnchorVerifiedIsProven sobre op-bad; next --advance --event reopen -> por-implementar; next -> specir.onto/por-implementar.

## Diferencia con la tarea
La tarea pide declarar (s/spec-status op por-implementar) en domain.clj. Con eso, `next --advance` NO reemplaza el valor: escribe en kimun/specir/onto.clj un spec-status nuevo (con :replaces) y el de domain.clj sigue ahi. Resultado: ambos elementos tienen 2 spec-status y doctor da shapes/Violation SpecStatusIsKnown ("More than 1 values ... spec-status") sobre op-ok y op-bad, ademas de lo esperado. Por eso el test afirma solo que op-ok no tiene AnchorVerifiedIsProven (no "ninguna violacion"). Sin spec-status en domain.clj, `next` falla: "`op-ok` has no state in any state machine". Para deskops/pill: tras advance el estado declarado en domain.clj queda duplicado; hay que quitarlo o pedir a kimun que advance lo reemplace.
Nota: el test dejo de afirmar "op-ok sin violaciones" por esto; no se toco nada fuera de tests/test_plugin.py.
