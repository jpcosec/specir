# Informe M1g

Cambios (worktree kimun-plugin-specir-m1g, sin commit):
- onto.clj: require vocab.dcterms; relación retirement-reason; formas IsNotRetired, HasAReplacement, HasARetirementReason, IsImplemented, ReplacementsAreImplemented, RetiredElementSaysWhy y ReplacementIsImplemented (las dos últimas Violation sobre SpecElement).
- onto/pkg.edn: vocab/dcterms 1.0.0 en :requires (más manifiestos refrescados con scripts/refresh_manifests.py).
- cli.clj: comando specir migrations.
- tests/test_plugin.py: test_versions_and_migrations_of_an_element.

Resultados:
- pytest -k test_versions_and_migrations: 1 passed, 8 deselected (53.5 s).
- kimun pkg check --lean: terminó con "warnings": [] (salida JSON con los paquetes).

Diferencias: ninguna conocida. Las formas nuevas no se listaron a mano en :provides; las puso refresh_manifests.py si corresponde. No se corrió la suite completa ni test_kimun_plugin_suite.py.
