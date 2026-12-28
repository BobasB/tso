from typing import Annotated, Literal, Self

from pydantic import Field, StrictBool, model_validator

from app.schemas.primitives import (
    CatalogId,
    DomainModel,
    InstanceId,
    NonEmptyString,
    ProvenancedModel,
)


class AdditiveTalentEffect(DomainModel):
    kind: Literal["additive"]
    target: Literal["army_capacity"]
    amount: Annotated[float, Field(strict=True, allow_inf_nan=False)]


class MultiplicativeTalentEffect(DomainModel):
    kind: Literal["multiplicative"]
    target: Literal["army_capacity"]
    factor: Annotated[float, Field(strict=True, allow_inf_nan=False)]


TalentEffect = Annotated[
    AdditiveTalentEffect | MultiplicativeTalentEffect, Field(discriminator="kind")
]


class GeneralDefinition(ProvenancedModel):
    id: CatalogId
    name: NonEmptyString
    army_capacity: Annotated[int, Field(strict=True, ge=0)] | None = None


class TalentDefinition(ProvenancedModel):
    id: CatalogId
    name: NonEmptyString
    effects: tuple[TalentEffect, ...]


class TalentConfiguration(DomainModel):
    talent_id: CatalogId
    level: Annotated[int, Field(strict=True, ge=0)]


class GeneralInstance(DomainModel):
    id: InstanceId
    definition_id: CatalogId
    talents: tuple[TalentConfiguration, ...]
    available: StrictBool

    @model_validator(mode="after")
    def unique_talents(self) -> Self:
        ids = [talent.talent_id for talent in self.talents]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate talent IDs are not allowed")
        return self
