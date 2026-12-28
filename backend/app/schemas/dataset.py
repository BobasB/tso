import json
import re
from pathlib import Path
from typing import Literal, Self

from pydantic import ValidationError, model_validator
from pydantic_core import PydanticCustomError

from app.schemas.generals import GeneralDefinition, TalentDefinition
from app.schemas.military import CombatAbility, EconomicCost, MilitaryUnit, Ruleset
from app.schemas.primitives import (
    CatalogId,
    DomainModel,
    Provenance,
    ProvenancedModel,
    VerificationStatus,
)

DATASET_SCHEMA_VERSION = "1.0.0"
_SEMVER = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


class DatasetCost(EconomicCost):
    id: CatalogId


class Dataset(DomainModel):
    schema_version: Literal["1.0.0"]
    provenance: Provenance
    generals: tuple[GeneralDefinition, ...]
    talents: tuple[TalentDefinition, ...]
    units: tuple[MilitaryUnit, ...]
    abilities: tuple[CombatAbility, ...]
    rulesets: tuple[Ruleset, ...]
    costs: tuple[DatasetCost, ...]

    @model_validator(mode="after")
    def validate_integrity(self) -> Self:
        ranks = {
            VerificationStatus.UNVERIFIED: 0,
            VerificationStatus.COMMUNITY_VERIFIED: 1,
            VerificationStatus.GAME_VERIFIED: 2,
        }
        for collection in (
            self.generals,
            self.talents,
            self.units,
            self.abilities,
            self.rulesets,
            self.costs,
        ):
            ids = [record.id for record in collection]
            if len(ids) != len(set(ids)):
                raise PydanticCustomError("duplicate_id", "duplicate ID in collection")
            for record in collection:
                status = record.provenance.verification_status
                dataset_status = self.provenance.verification_status
                if dataset_status != VerificationStatus.DEPRECATED and (
                    status == VerificationStatus.DEPRECATED
                    or ranks[dataset_status] > ranks[status]
                ):
                    raise PydanticCustomError(
                        "verification_mismatch",
                        "dataset verification exceeds a contained record",
                    )
        return self

    def is_trusted_for_production(self) -> bool:
        records: tuple[ProvenancedModel, ...] = (
            *self.generals,
            *self.talents,
            *self.units,
            *self.abilities,
            *self.rulesets,
            *self.costs,
        )
        ability_ids = {ability.id for ability in self.abilities}
        return (
            bool(records)
            and self.provenance.is_trusted_for_production()
            and self.provenance.dataset_version.casefold() != "unknown"
            and all(record.provenance.is_trusted_for_production() for record in records)
            and all(
                record.provenance.dataset_version == self.provenance.dataset_version
                and record.provenance.game_version == self.provenance.game_version
                for record in records
            )
            and all(general.army_capacity is not None for general in self.generals)
            and all(talent.effects for talent in self.talents)
            and all(unit.category is not None for unit in self.units)
            and all(
                ability_id in ability_ids
                for unit in self.units
                for ability_id in unit.ability_ids
            )
            and not self.abilities
            and all(
                ruleset.rules
                and all(
                    rule.formula_id and rule.production_usable for rule in ruleset.rules
                )
                for ruleset in self.rulesets
            )
            and all(
                cost.resources or cost.production_time is not None
                for cost in self.costs
            )
        )


class DatasetLoadError(ValueError):
    def __init__(self, category: str, message: str, details: object = None) -> None:
        super().__init__(message)
        self.category = category
        self.details = details


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"invalid JSON constant: {value}")


def load_dataset_json(document: str | bytes) -> Dataset:
    try:
        data = json.loads(document, parse_constant=_reject_json_constant)
    except (ValueError, UnicodeDecodeError) as exc:
        raise DatasetLoadError("invalid_json", "invalid JSON document") from exc
    if isinstance(data, dict) and "schema_version" in data:
        version = data["schema_version"]
        if isinstance(version, str) and _SEMVER.fullmatch(version):
            if version != DATASET_SCHEMA_VERSION:
                raise DatasetLoadError(
                    "unsupported_schema",
                    f"dataset schema {version} is unsupported; "
                    f"supported version is {DATASET_SCHEMA_VERSION}",
                    {
                        "file_type": "dataset",
                        "supplied": version,
                        "supported": DATASET_SCHEMA_VERSION,
                    },
                )
        else:
            raise DatasetLoadError(
                "invalid_field", "malformed schema_version", {"field": "schema_version"}
            )
    try:
        return Dataset.model_validate(data)
    except ValidationError as exc:
        errors = exc.errors(
            include_url=False, include_context=False, include_input=False
        )
        categories = {
            "missing": "missing_field",
            "extra_forbidden": "unknown_field",
            "duplicate_id": "duplicate_id",
            "verification_mismatch": "verification_mismatch",
        }
        category = categories.get(errors[0]["type"], "invalid_field")
        raise DatasetLoadError(category, "dataset validation failed", errors) from exc


def load_dataset_file(path: str | Path) -> Dataset:
    return load_dataset_json(Path(path).read_bytes())


def dataset_json_schema() -> dict[str, object]:
    return Dataset.model_json_schema()
