"""The types that describe a product's interface beyond screens, controls and actions: views,
states and their shared machines, the pieces of a component library and their use, and the
environments and example data a screen is looked at with.

They extend IFML as `domain.py` does: a view is a view container nested in another (`belongs_to`),
a state transition is `state -triggers-> action(event, guard) -navigates_to-> state`, and an
instance is a view component placed in a view. Every field a document may lack is `optrev`, so it
leaves no line and reads back as its default."""

from __future__ import annotations

import json

from pydantic import Field, field_validator, model_validator

from specir.models.domain import InterfaceScreenDoc, SpecIRNodeDoc, _template


class InterfaceViewDoc(InterfaceScreenDoc):
    """A view inside a screen or inside another view (a nested IFML view container)."""

    __semantics__ = {"type": ["specir", "node", "interface_screen", "interface_view"], "layer": ["interface"]}
    __template__ = _template([("route", "optrev"), ("component", "optrev"), ("key", "optrev"), ("kind", "optrev"), ("question", "optrev"), ("main_action", "optrev"), ("decides", "optrev"), ("exists_if", "optrev"), ("terms", "optrev,list"), ("order", "optrev")])

    order: int | None = Field(default=None, description="Its place among the views of its container.")


class InterfaceStateDoc(SpecIRNodeDoc):
    """A state a view, the shell or a shared machine can be in (not a domain entity's `StateDoc`)."""

    __semantics__ = {"type": ["specir", "node", "interface_state"], "layer": ["interface"]}
    __template__ = _template([("key", "optrev"), ("kind", "optrev"), ("machine_state", "optrev")])

    key: str | None = Field(default=None, description="Short id of the state inside its view or machine, e.g. loading.")
    kind: str | None = Field(default=None, description="loading, empty, ready, error, forbidden, open, tour or own. The same kind in a view replaces the machine's.")
    machine_state: str | None = Field(default=None, description="The state of the state machine in the code that implements it.")


class InterfaceMachineDoc(SpecIRNodeDoc):
    """States and transitions many views share, declared once (`uses_machine`)."""

    __semantics__ = {"type": ["specir", "node", "interface_machine"], "layer": ["interface"]}
    __template__ = _template([("machine", "optrev")])

    machine: str | None = Field(default=None, description="The state machine in the code.")


class InterfaceComponentDoc(SpecIRNodeDoc):
    """A piece of a component library."""

    __semantics__ = {"type": ["specir", "node", "interface_component"], "layer": ["interface"]}
    __template__ = _template([("package", "optrev"), ("subpath", "optrev"), ("props", "optrev,list"), ("variants", "optrev,list"), ("own_states", "optrev,list"), ("availability", "optrev"), ("duplicate_of", "optrev")])

    package: str | None = Field(default=None, description="The library package that ships it.")
    subpath: str | None = Field(default=None, description="Its entry point inside the package.")
    props: list[str] | None = Field(default=None, description="Its prop names.")
    variants: list[str] | None = Field(default=None, description="Its named variants.")
    own_states: list[str] | None = Field(default=None, description="The states of the piece itself, independent of any screen.")
    availability: str | None = Field(default=None, description="exists (default), missing or duplicate.")
    duplicate_of: str | None = Field(default=None, description="Export id of the piece it duplicates.")

    @model_validator(mode="after")
    def _duplicate(self) -> "InterfaceComponentDoc":
        if self.duplicate_of and self.availability != "duplicate":
            raise ValueError("duplicate_of needs availability: duplicate")
        return self


class InterfaceInstanceDoc(SpecIRNodeDoc):
    """A library piece placed in a view (`instance_of`, `belongs_to`, `appears_in`)."""

    __semantics__ = {"type": ["specir", "node", "interface_instance"], "layer": ["interface"]}
    __template__ = _template([("variant", "optrev"), ("slot", "optrev"), ("order", "optrev"), ("fields", "optrev,list")])

    variant: str | None = Field(default=None, description="The variant of the piece used here.")
    slot: str | None = Field(default=None, description="Where in the view it sits.")
    order: int | None = Field(default=None, description="Its place among the instances of its view.")
    fields: list[str] | None = Field(default=None, description="The contract fields it shows, as dot paths with [] for lists (items[].name).")


class EnvironmentDoc(SpecIRNodeDoc):
    """Where a product is looked at: what it deploys and activates, and with what data."""

    __semantics__ = {"type": ["specir", "node", "environment"], "layer": ["system"]}
    __template__ = _template([("kind", "optrev"), ("seed", "optrev")])

    kind: str | None = Field(default=None, description="generated_demo, seeded_lab or real.")
    seed: str | None = Field(default=None, description="How its data is made.")


class InterfaceExampleDoc(SpecIRNodeDoc):
    """A curated example of the data a view shows in one state."""

    __semantics__ = {"type": ["specir", "node", "interface_example"], "layer": ["interface"]}
    __template__ = _template([("view", "rev"), ("state", "optrev"), ("data", "rev,dict")])

    view: str = Field(description="Export id of the view it is an example of.")
    state: str | None = Field(default=None, description="The state it shows.")
    data: dict[str, str] = Field(description="The response of each operation, as JSON text, by the operation's export id.")

    @field_validator("data")
    @classmethod
    def _json(cls, value: dict[str, str]) -> dict[str, str]:
        for operation, text in value.items():
            try:
                json.loads(text)
            except ValueError as error:
                raise ValueError(f"the example of {operation} is not JSON: {error}") from error
        return value


INTERFACE_MODELS: tuple[type[SpecIRNodeDoc], ...] = (
    InterfaceViewDoc,
    InterfaceStateDoc,
    InterfaceMachineDoc,
    InterfaceComponentDoc,
    InterfaceInstanceDoc,
    EnvironmentDoc,
    InterfaceExampleDoc,
)
