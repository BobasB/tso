import json
import re
from typing import Literal, Self

from pydantic import ValidationError, model_validator
from pydantic_core import PydanticCustomError

from app.schemas.dataset import Dataset
from app.schemas.generals import GeneralInstance
from app.schemas.primitives import DomainModel, InstanceId, NonEmptyString

PROFILE_SCHEMA_VERSION = "1.0.0"
_SEMVER = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


class Profile(DomainModel):
    schema_version: Literal["1.0.0"]
    id: InstanceId
    dataset_version: NonEmptyString
    game_version: NonEmptyString
    generals: tuple[GeneralInstance, ...]

    @model_validator(mode="after")
    def unique_instances(self) -> Self:
        ids = [general.id for general in self.generals]
        if len(ids) != len(set(ids)):
            raise PydanticCustomError("duplicate_id", "duplicate general instance ID")
        return self


class ProfileImportError(ValueError):
    def __init__(self, category: str, message: str, details: object = None) -> None:
        super().__init__(message)
        self.category = category
        self.details = details


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"invalid JSON constant: {value}")


def import_profile(document: str | dict[str, object], dataset: Dataset) -> Profile:
    if isinstance(document, str):
        try:
            data = json.loads(document, parse_constant=_reject_json_constant)
        except ValueError:
            raise ProfileImportError("invalid_json", "invalid JSON document") from None
    else:
        data = document

    if isinstance(data, dict) and "schema_version" in data:
        version = data["schema_version"]
        if not isinstance(version, str) or not _SEMVER.fullmatch(version):
            raise ProfileImportError(
                "invalid_field", "malformed schema_version", {"field": "schema_version"}
            )
        if version != PROFILE_SCHEMA_VERSION:
            raise ProfileImportError(
                "unsupported_schema",
                "unsupported profile schema",
                {
                    "file_type": "profile",
                    "supplied": version,
                    "supported": PROFILE_SCHEMA_VERSION,
                },
            )
    try:
        profile = Profile.model_validate(data)
    except ValidationError as exc:
        errors = exc.errors(
            include_url=False, include_context=False, include_input=False
        )
        categories = {
            "missing": "missing_field",
            "extra_forbidden": "unknown_field",
            "duplicate_id": "duplicate_id",
        }
        category = categories.get(errors[0]["type"], "invalid_field")
        raise ProfileImportError(
            category, "profile validation failed", errors
        ) from None

    for field in ("dataset_version", "game_version"):
        expected = getattr(dataset.provenance, field)
        actual = getattr(profile, field)
        if actual != expected:
            raise ProfileImportError(
                "data_version_mismatch",
                "profile and dataset versions differ",
                {"field": field, "expected": expected, "actual": actual},
            )

    general_ids = {general.id for general in dataset.generals}
    talent_ids = {talent.id for talent in dataset.talents}
    for general in profile.generals:
        if general.definition_id not in general_ids:
            raise ProfileImportError(
                "unknown_reference",
                "unknown general definition",
                {"field": "definition_id", "id": general.definition_id},
            )
        for talent in general.talents:
            if talent.talent_id not in talent_ids:
                raise ProfileImportError(
                    "unknown_reference",
                    "unknown talent",
                    {"field": "talent_id", "id": talent.talent_id},
                )
    return profile


def export_profile(profile: Profile) -> dict[str, object]:
    document = profile.model_dump(mode="json")
    generals = sorted(profile.generals, key=lambda general: str(general.id))
    document["generals"] = [
        {
            **general.model_dump(mode="json"),
            "talents": [
                talent.model_dump(mode="json")
                for talent in sorted(
                    general.talents, key=lambda talent: talent.talent_id
                )
            ],
        }
        for general in generals
    ]
    return document


def export_profile_json(profile: Profile) -> str:
    return json.dumps(export_profile(profile), sort_keys=True, separators=(",", ":"))


def profile_json_schema() -> dict[str, object]:
    return Profile.model_json_schema()
