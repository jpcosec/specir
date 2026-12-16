"""The domain models of specIR (SLDB `StructuredNLDoc` subclasses); see `specir.models.domain`."""

from specir.models.catalog_composition import CatalogCompositionDoc
from specir.models.domain import (
    DOMAIN_MODELS as _BASE_MODELS,
    PROVENANCE_FIELDS,
    ApiFieldDoc,
    ApiOperationDoc,
    CapabilityDoc,
    DomainEntityDoc,
    DomainOperationDoc,
    EntityAttributeDoc,
    HandlerDoc,
    InterfaceActionDoc,
    InterfaceControlDoc,
    InterfaceFieldDoc,
    InterfaceScreenDoc,
    PieceDoc,
    PolicyDoc,
    SpecIRNodeDoc,
    StateDoc,
    TableDoc,
    check_provenance,
)
from specir.models.interface import (
    INTERFACE_MODELS,
    EnvironmentDoc,
    InterfaceComponentDoc,
    InterfaceExampleDoc,
    InterfaceInstanceDoc,
    InterfaceMachineDoc,
    InterfaceStateDoc,
    InterfaceViewDoc,
)

#: Every domain type specIR registers in a store.
DOMAIN_MODELS = (*_BASE_MODELS, *INTERFACE_MODELS)

__all__ = [
    "INTERFACE_MODELS",
    "EnvironmentDoc",
    "InterfaceComponentDoc",
    "InterfaceExampleDoc",
    "InterfaceInstanceDoc",
    "InterfaceMachineDoc",
    "InterfaceStateDoc",
    "InterfaceViewDoc",
    "DOMAIN_MODELS",
    "PROVENANCE_FIELDS",
    "ApiFieldDoc",
    "ApiOperationDoc",
    "CapabilityDoc",
    "CatalogCompositionDoc",
    "DomainEntityDoc",
    "DomainOperationDoc",
    "EntityAttributeDoc",
    "HandlerDoc",
    "InterfaceActionDoc",
    "InterfaceControlDoc",
    "InterfaceFieldDoc",
    "InterfaceScreenDoc",
    "PieceDoc",
    "PolicyDoc",
    "SpecIRNodeDoc",
    "StateDoc",
    "TableDoc",
    "check_provenance",
]
