(ns specir.onto
  "Compiled Ring 1 declarations from Pydantic StructuredNLDoc models: SpecIRNodeDoc, ApiFieldDoc, ApiOperationDoc, DomainOperationDoc, CapabilityDoc, DomainEntityDoc, EntityAttributeDoc, HandlerDoc, InterfaceActionDoc, InterfaceControlDoc, InterfaceFieldDoc, InterfaceScreenDoc, PieceDoc, PolicyDoc, StateDoc, TableDoc."
  {:iri "urn:kimun:pkg:specir:onto:" :vocab vocab.rdf :how :declared :by "sldb-compiler"}
  (:require [vocab.rdf :as rdf]
            [vocab.rdfs :as rdfs]
            [vocab.sh :as sh]))

;; Domain relations derived from model fields
(relation has-template "Original StructuredNLDoc __template__ string attached to class A." {:kind :property})
(relation semantic-facet "Compiled semantic facet token attached to class A." {:kind :property})
(relation accepted-by "The materialization contract names the test that accredits the capability (target_identity `<path>::<test name>`). A capability is met when that test passes; no field says so." {:kind :object})
(relation accessible-name "Its accessible name as declared staticly (aria-label, or title when there is no aria-label)." {:kind :property})
(relation audience "Who the capability is for, at least one: 'agente', 'JP', 'graph_ui'." {:kind :property})
(relation belongs-to "The interface control is shown on the interface screen (an IFML view container). A control belongs to exactly one screen." {:kind :object})
(relation bound-to "The interface field shows or sends the API field. An interface field bound to no API field has no serializer attribute behind it." {:kind :object})
(relation columns "The columns the model knows of." {:kind :property})
(relation component "The interface component that renders it (e.g. a React component name)." {:kind :property})
(relation depends-on "The piece imports code of the target piece (an absolute import of its top-level package; a relative import stays inside the piece, a conditional or nested one counts). It is the fact an architecture invariant forbids or requires, such as \"graph_ui does not depend on pron\". The edge lists where each import is in `attributes.sitios`." {:kind :object})
(relation desconocidos "Fields whose value is not known (null), each with the reason (IR05 D2-B)." {:kind :property})
(relation description "Markdown section describing the element." {:kind :property})
(relation entity "Export id of the DomainEntityDoc this is an attribute of (DomainEntityDoc:<name>)." {:kind :object})
(relation event "The interface event the action answers (click, submit)." {:kind :property})
(relation evidencia "What the verification rests on (a test, an anchored observation); empty while sin_verificar." {:kind :property})
(relation executes "The handler runs the domain operation. The operation is the capability; the handler is one of the ways to reach it." {:kind :object})
(relation field-of "The API field is part of what the API operation receives or returns." {:kind :object})
(relation field-type "The field class that declares the attribute (e.g. CharField, ForeignKey)." {:kind :property})
(relation framework "The framework the handler is written in (e.g. django-rest-framework)." {:kind :property})
(relation governed-by "The domain operation may run only as the policy allows." {:kind :object})
(relation handled-by "The API operation is received by the backend handler. An operation has one handler; a handler may receive several operations." {:kind :object})
(relation has-attribute "The domain entity carries the attribute (a field its model declares). TableDoc.columns is the database's view of the same fields and does not replace this edge, which stays at the entity's own names and field types." {:kind :object})
(relation invokes "The interface action calls the API operation. An action that invokes no operation of the API does nothing the backend knows of." {:kind :object})
(relation kind "What kind of control it is: button, menu_item, form, link." {:kind :property})
(relation method "The HTTP method (GET, POST, ...)." {:kind :property})
(relation navigates-to "The interface action changes the route to the target screen (an IFML navigation flow). An action that navigates to no screen stays on its screen." {:kind :object})
(relation origen "How the claim was obtained (IR05 D1-B): observado, derivado, inferido or declarado." {:kind :property})
(relation persisted-in "The domain entity is stored in the table." {:kind :object})
(relation relates-to "A relational attribute of the source entity points at the target entity. The edge carries the field in attributes.field and its cardinality in attributes.cardinality (one_to_one, many_to_one or many_to_many, as the declaring field dictates); the relation type itself allows any multiplicity because each field decides." {:kind :object})
(relation role "Its role for get_by_role: the explicit role attribute, or the implicit role of a native HTML element." {:kind :property})
(relation route "The route template, e.g. /posts/{id}/publish." {:kind :property})
(relation schema-name "The database schema the table lives in." {:kind :property})
(relation serializer "The serializer or schema that declares it." {:kind :property})
(relation statement "The policy as one sentence." {:kind :property})
(relation symbol "The operation's qualified name in the code." {:kind :property})
(relation test-id "How to find it on the page first: its static data-testid attribute, when the code declares one." {:kind :property})
(relation title "The element's name, shown as the H1 heading." {:kind :property})
(relation transitions "The domain operation moves its entity into the target state." {:kind :object})
(relation triggers "Using the interface control starts the interface action. The control is where the user acts; the action is what the interface does, which other controls may start too." {:kind :object})
(relation verificacion "Whether someone confirmed it (IR05 D1-B): sin_verificar, verificado or refutado." {:kind :property})
(relation verificado-por "Who verified or refuted it: human:<id> or check:<id>; empty while sin_verificar." {:kind :property})
(relation writes "The domain operation changes the entity or the table. Only a domain operation writes; an interface control or a handler that writes directly skips the operation and its policy." {:kind :object})

;; Class hierarchy
(rdf/type specir.onto/SpecIRNodeDoc rdfs/Class)
(semantic-facet specir.onto/SpecIRNodeDoc "layer:system")
(semantic-facet specir.onto/SpecIRNodeDoc "type:node")
(semantic-facet specir.onto/SpecIRNodeDoc "type:specir")
(rdf/type specir.onto/ApiFieldDoc rdfs/Class)
(rdfs/subClassOf specir.onto/ApiFieldDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/ApiFieldDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\nserializer: ⸢optrev•serializer⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/ApiFieldDoc "layer:api")
(semantic-facet specir.onto/ApiFieldDoc "type:api_field")
(semantic-facet specir.onto/ApiFieldDoc "type:node")
(semantic-facet specir.onto/ApiFieldDoc "type:specir")
(rdf/type specir.onto/ApiOperationDoc rdfs/Class)
(rdfs/subClassOf specir.onto/ApiOperationDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/ApiOperationDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\nmethod: ⸢optrev•method⸥\nroute: ⸢optrev•route⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/ApiOperationDoc "layer:api")
(semantic-facet specir.onto/ApiOperationDoc "type:api_operation")
(semantic-facet specir.onto/ApiOperationDoc "type:node")
(semantic-facet specir.onto/ApiOperationDoc "type:specir")
(rdf/type specir.onto/DomainOperationDoc rdfs/Class)
(rdfs/subClassOf specir.onto/DomainOperationDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/DomainOperationDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\nsymbol: ⸢optrev•symbol⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/DomainOperationDoc "layer:domain")
(semantic-facet specir.onto/DomainOperationDoc "type:domain_operation")
(semantic-facet specir.onto/DomainOperationDoc "type:node")
(semantic-facet specir.onto/DomainOperationDoc "type:specir")
(rdf/type specir.onto/CapabilityDoc rdfs/Class)
(rdfs/subClassOf specir.onto/CapabilityDoc specir.onto/DomainOperationDoc)
(has-template specir.onto/CapabilityDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\nsymbol: ⸢optrev•symbol⸥\naudience: ⸢rev,list•audience⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/CapabilityDoc "layer:domain")
(semantic-facet specir.onto/CapabilityDoc "type:capability")
(semantic-facet specir.onto/CapabilityDoc "type:domain_operation")
(semantic-facet specir.onto/CapabilityDoc "type:node")
(semantic-facet specir.onto/CapabilityDoc "type:specir")
(rdf/type specir.onto/DomainEntityDoc rdfs/Class)
(rdfs/subClassOf specir.onto/DomainEntityDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/DomainEntityDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\nsymbol: ⸢optrev•symbol⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/DomainEntityDoc "layer:domain")
(semantic-facet specir.onto/DomainEntityDoc "type:domain_entity")
(semantic-facet specir.onto/DomainEntityDoc "type:node")
(semantic-facet specir.onto/DomainEntityDoc "type:specir")
(rdf/type specir.onto/EntityAttributeDoc rdfs/Class)
(rdfs/subClassOf specir.onto/EntityAttributeDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/EntityAttributeDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\nentity: ⸢rev•entity⸥\nfield_type: ⸢optrev•field_type⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/EntityAttributeDoc "layer:domain")
(semantic-facet specir.onto/EntityAttributeDoc "type:entity_attribute")
(semantic-facet specir.onto/EntityAttributeDoc "type:node")
(semantic-facet specir.onto/EntityAttributeDoc "type:specir")
(rdf/type specir.onto/HandlerDoc rdfs/Class)
(rdfs/subClassOf specir.onto/HandlerDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/HandlerDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\nframework: ⸢optrev•framework⸥\nsymbol: ⸢optrev•symbol⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/HandlerDoc "layer:backend")
(semantic-facet specir.onto/HandlerDoc "type:handler")
(semantic-facet specir.onto/HandlerDoc "type:node")
(semantic-facet specir.onto/HandlerDoc "type:specir")
(rdf/type specir.onto/InterfaceActionDoc rdfs/Class)
(rdfs/subClassOf specir.onto/InterfaceActionDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/InterfaceActionDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\nevent: ⸢optrev•event⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/InterfaceActionDoc "layer:interface")
(semantic-facet specir.onto/InterfaceActionDoc "type:interface_action")
(semantic-facet specir.onto/InterfaceActionDoc "type:node")
(semantic-facet specir.onto/InterfaceActionDoc "type:specir")
(rdf/type specir.onto/InterfaceControlDoc rdfs/Class)
(rdfs/subClassOf specir.onto/InterfaceControlDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/InterfaceControlDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\nkind: ⸢optrev•kind⸥\ncomponent: ⸢optrev•component⸥\ntest_id: ⸢optrev•test_id⸥\naccessible_name: ⸢optrev•accessible_name⸥\nrole: ⸢optrev•role⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/InterfaceControlDoc "layer:interface")
(semantic-facet specir.onto/InterfaceControlDoc "type:interface_control")
(semantic-facet specir.onto/InterfaceControlDoc "type:node")
(semantic-facet specir.onto/InterfaceControlDoc "type:specir")
(rdf/type specir.onto/InterfaceFieldDoc rdfs/Class)
(rdfs/subClassOf specir.onto/InterfaceFieldDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/InterfaceFieldDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\ncomponent: ⸢optrev•component⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/InterfaceFieldDoc "layer:interface")
(semantic-facet specir.onto/InterfaceFieldDoc "type:interface_field")
(semantic-facet specir.onto/InterfaceFieldDoc "type:node")
(semantic-facet specir.onto/InterfaceFieldDoc "type:specir")
(rdf/type specir.onto/InterfaceScreenDoc rdfs/Class)
(rdfs/subClassOf specir.onto/InterfaceScreenDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/InterfaceScreenDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\nroute: ⸢optrev•route⸥\ncomponent: ⸢optrev•component⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/InterfaceScreenDoc "layer:interface")
(semantic-facet specir.onto/InterfaceScreenDoc "type:interface_screen")
(semantic-facet specir.onto/InterfaceScreenDoc "type:node")
(semantic-facet specir.onto/InterfaceScreenDoc "type:specir")
(rdf/type specir.onto/PieceDoc rdfs/Class)
(rdfs/subClassOf specir.onto/PieceDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/PieceDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\n\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/PieceDoc "layer:system")
(semantic-facet specir.onto/PieceDoc "type:node")
(semantic-facet specir.onto/PieceDoc "type:piece")
(semantic-facet specir.onto/PieceDoc "type:specir")
(rdf/type specir.onto/PolicyDoc rdfs/Class)
(rdfs/subClassOf specir.onto/PolicyDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/PolicyDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\nstatement: ⸢optrev•statement⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/PolicyDoc "layer:domain")
(semantic-facet specir.onto/PolicyDoc "type:node")
(semantic-facet specir.onto/PolicyDoc "type:policy")
(semantic-facet specir.onto/PolicyDoc "type:specir")
(rdf/type specir.onto/StateDoc rdfs/Class)
(rdfs/subClassOf specir.onto/StateDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/StateDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\nentity: ⸢rev•entity⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/StateDoc "layer:domain")
(semantic-facet specir.onto/StateDoc "type:node")
(semantic-facet specir.onto/StateDoc "type:specir")
(semantic-facet specir.onto/StateDoc "type:state")
(rdf/type specir.onto/TableDoc rdfs/Class)
(rdfs/subClassOf specir.onto/TableDoc specir.onto/SpecIRNodeDoc)
(has-template specir.onto/TableDoc "---\norigen: ⸢rev•origen⸥\nverificacion: ⸢rev•verificacion⸥\nverificado_por: ⸢rev•verificado_por⸥\nevidencia: ⸢rev•evidencia⸥\ndesconocidos: ⸢rev,dict•desconocidos⸥\nschema_name: ⸢optrev•schema_name⸥\ncolumns: ⸢rev,list•columns⸥\n---\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet specir.onto/TableDoc "layer:data")
(semantic-facet specir.onto/TableDoc "type:node")
(semantic-facet specir.onto/TableDoc "type:specir")
(semantic-facet specir.onto/TableDoc "type:table")

;; SHACL shapes
(sh/NodeShape specir.onto/SpecIRNodeDocShape
  {sh/targetClass specir.onto/SpecIRNodeDoc
   sh/property [{sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/ApiFieldDocShape
  {sh/targetClass specir.onto/ApiFieldDoc
   sh/property [{sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/serializer sh/maxCount 1}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/ApiOperationDocShape
  {sh/targetClass specir.onto/ApiOperationDoc
   sh/property [{sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/method sh/maxCount 1}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/route sh/maxCount 1}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/DomainOperationDocShape
  {sh/targetClass specir.onto/DomainOperationDoc
   sh/property [{sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/symbol sh/maxCount 1}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/CapabilityDocShape
  {sh/targetClass specir.onto/CapabilityDoc
   sh/property [{sh/path specir.onto/audience sh/minCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/symbol sh/maxCount 1}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/DomainEntityDocShape
  {sh/targetClass specir.onto/DomainEntityDoc
   sh/property [{sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/symbol sh/maxCount 1}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/EntityAttributeDocShape
  {sh/targetClass specir.onto/EntityAttributeDoc
   sh/property [{sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/entity sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/field-type sh/maxCount 1}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/HandlerDocShape
  {sh/targetClass specir.onto/HandlerDoc
   sh/property [{sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/framework sh/maxCount 1}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/symbol sh/maxCount 1}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/InterfaceActionDocShape
  {sh/targetClass specir.onto/InterfaceActionDoc
   sh/property [{sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/event sh/maxCount 1}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/InterfaceControlDocShape
  {sh/targetClass specir.onto/InterfaceControlDoc
   sh/property [{sh/path specir.onto/accessible-name sh/maxCount 1}
                {sh/path specir.onto/component sh/maxCount 1}
                {sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/kind sh/maxCount 1}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/role sh/maxCount 1}
                {sh/path specir.onto/test-id sh/maxCount 1}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/InterfaceFieldDocShape
  {sh/targetClass specir.onto/InterfaceFieldDoc
   sh/property [{sh/path specir.onto/component sh/maxCount 1}
                {sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/InterfaceScreenDocShape
  {sh/targetClass specir.onto/InterfaceScreenDoc
   sh/property [{sh/path specir.onto/component sh/maxCount 1}
                {sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/route sh/maxCount 1}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/PieceDocShape
  {sh/targetClass specir.onto/PieceDoc
   sh/property [{sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/PolicyDocShape
  {sh/targetClass specir.onto/PolicyDoc
   sh/property [{sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/statement sh/maxCount 1}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/StateDocShape
  {sh/targetClass specir.onto/StateDoc
   sh/property [{sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/entity sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape specir.onto/TableDocShape
  {sh/targetClass specir.onto/TableDoc
   sh/property [{sh/path specir.onto/columns sh/datatype xsd/string}
                {sh/path specir.onto/desconocidos sh/maxCount 1}
                {sh/path specir.onto/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/evidencia sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1 sh/in ["declarado" "derivado" "inferido" "observado"]}
                {sh/path specir.onto/schema-name sh/maxCount 1}
                {sh/path specir.onto/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path specir.onto/verificacion sh/maxCount 1 sh/in ["refutado" "sin_verificar" "verificado"]}
                {sh/path specir.onto/verificado-por sh/maxCount 1 sh/datatype xsd/string}]})
