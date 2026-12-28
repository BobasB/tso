from typing import Annotated, Literal, Self

from pydantic import Field, StrictBool, model_validator

from app.schemas.primitives import (
    CatalogId,
    DomainModel,
    MechanicAuditState,
    NonEmptyString,
    ProvenancedModel,
)

NonNegativeQuantity = Annotated[int, Field(strict=True, ge=0)]
NonNegativeNumber = Annotated[float, Field(strict=True, ge=0, allow_inf_nan=False)]


class CombatAbility(ProvenancedModel):
    id: CatalogId
    name: NonEmptyString


class MilitaryUnit(ProvenancedModel):
    id: CatalogId
    name: NonEmptyString
    category: Literal["player", "enemy"] | None
    ability_ids: tuple[CatalogId, ...] = ()


class RulesetRule(DomainModel):
    id: CatalogId
    formula_id: CatalogId | None = None
    audit_state: MechanicAuditState
    production_usable: StrictBool = False

    @model_validator(mode="after")
    def validate_production_use(self) -> Self:
        if self.production_usable and self.audit_state != MechanicAuditState.VERIFIED:
            raise ValueError("production-usable rules must have a verified audit state")
        return self


class Ruleset(ProvenancedModel):
    id: CatalogId
    rules: tuple[RulesetRule, ...]

    @model_validator(mode="after")
    def unique_rules(self) -> Self:
        ids = [rule.id for rule in self.rules]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate rule IDs are not allowed")
        return self


class ResourceQuantity(DomainModel):
    resource_id: CatalogId
    quantity: NonNegativeQuantity


class ProductionTime(DomainModel):
    seconds: NonNegativeNumber
    building_context: NonEmptyString | None = None


class EconomicCost(ProvenancedModel):
    resources: tuple[ResourceQuantity, ...] = ()
    alternative_scarcity_cost: NonNegativeNumber | None = None
    production_time: ProductionTime | None = None

    @model_validator(mode="after")
    def unique_resources(self) -> Self:
        ids = [resource.resource_id for resource in self.resources]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate resource IDs are not allowed")
        return self


class UnitQuantityState(DomainModel):
    availability: NonNegativeQuantity | None = None
    initial: NonNegativeQuantity | None = None
    assigned: NonNegativeQuantity | None = None
    losses: NonNegativeQuantity | None = None
    survivors: NonNegativeQuantity | None = None
    loss_cost: EconomicCost | None = None

    @model_validator(mode="after")
    def validate_assignment(self) -> Self:
        if self.assigned is not None:
            if self.availability is not None and self.assigned > self.availability:
                raise ValueError("assigned quantity cannot exceed availability")
            if self.initial is not None and self.assigned > self.initial:
                raise ValueError("assigned quantity cannot exceed initial quantity")
        return self
