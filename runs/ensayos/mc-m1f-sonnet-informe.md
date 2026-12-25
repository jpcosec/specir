# Informe M1f

## Cambios
- packages/specir/onto/src/specir/onto.clj: relaciones has-part, checked-by-rule (objeto) y accepted-by-person (propiedad); marcadoras AnchorVerified, RuleVerified, PartsVerified, PersonVerified (subclases de SpecElement); la tabla de M1b como hechos rdfs/subClassOf; formas ElementIsNotImplemented, AnchorVerifiedIsProven, RuleVerifiedIsProven, PartsVerifiedIsProven, PersonVerifiedIsProven (Violation, sh/or con ElementIsNotImplemented) y ImplementedElementHasAForm.
- Formas auxiliares con nombre: AnchorEvidenceIsComplete, RuleEvidenceIsComplete, PartsAreImplemented, PartIsImplemented, AcceptanceIsComplete, IsAnchorVerified, IsRuleVerified, IsPartsVerified, IsPersonVerified. Todas en :provides :shapes de pkg.edn; refresh_manifests.py corrido.
- tests/test_plugin.py: test_an_implemented_element_proves_it_in_the_form_its_class_picks (cuatro formas cumple/viola, clase app.specir/Inventada, elemento sin forma).

## Resultados
- pytest -k "proves_it_in_the_form": 1 passed.
- kimun pkg check --lean: ok true.
- No se corrio la suite completa ni test_kimun_plugin_suite.py (como pide el encargo).

## Diferencias con la tarea
1. Las alternativas de ImplementedElementHasAForm no pueden ser `{sh/class X}` en linea dentro de sh/or (kimun da session/bad-node); son cuatro formas con nombre IsXVerified, cada una con sh/class.
2. Capability es subclase de DomainOperation, que es AnchorVerified. Al hacer Capability PartsVerified, hereda las dos formas: un Capability implementado debe cumplir partes Y ancla (implemented-by, verified-at, evidenced-by). Ademas CapabilityHasAnAcceptanceTest (ya existente) tambien lo marca. No lo resolvi (habria que quitar la herencia o decidir la regla): decision de JP. El test usa InterfaceScreen para la forma de partes.
3. Un ancla a un .md no admite {:docstring ...}; en el test se uso un localizador de titulos ["Prod"].
4. Lo de vencimiento (kimun declare anchors --since) queda fuera de SHACL, como indica la tarea.
