from copy import deepcopy
from uuid import uuid4

import pytest
from pydantic import TypeAdapter, ValidationError

from app.schemas.primitives import (
    CatalogId,
    InstanceId,
    MechanicAuditState,
    Provenance,
    SourceReference,
    VerificationStatus,
)


@pytest.fixture
def synthetic_provenance() -> dict[str, object]:
    return {
        "dataset_version": "synthetic-dataset",
        "game_version": "synthetic-game",
        "source": [
            {
                "title": "Synthetic source",
                "retrieved_at": "2026-01-01",
                "local_artifact": "synthetic/source.json",
            }
        ],
        "updated_at": "2026-01-01T00:00:00Z",
        "verified_at": "2026-01-02T00:00:00Z",
        "verification_status": "community_verified",
    }


def test_synthetic_provenance_round_trip_and_trust(
    synthetic_provenance: dict[str, object],
) -> None:
    record = Provenance.model_validate(synthetic_provenance)
    assert record.is_trusted_for_production()
    assert Provenance.model_validate_json(record.model_dump_json()) == record
    assert {status.value for status in VerificationStatus} == {
        "unverified",
        "community_verified",
        "game_verified",
        "deprecated",
    }
    assert {state.value for state in MechanicAuditState} == {
        "verified",
        "partially_verified",
        "unverified",
        "conflicting",
    }


@pytest.mark.parametrize(
    "field",
    [
        "dataset_version",
        "game_version",
        "source",
        "updated_at",
        "verified_at",
        "verification_status",
    ],
)
def test_synthetic_provenance_requires_every_field(
    synthetic_provenance: dict[str, object], field: str
) -> None:
    del synthetic_provenance[field]
    with pytest.raises(ValidationError):
        Provenance.model_validate(synthetic_provenance)


@pytest.mark.parametrize("status", ["community_verified", "game_verified"])
@pytest.mark.parametrize("field,value", [("source", []), ("verified_at", None)])
def test_verified_requires_sources_and_date(
    synthetic_provenance: dict[str, object], status: str, field: str, value: object
) -> None:
    synthetic_provenance.update({"verification_status": status, field: value})
    with pytest.raises(ValidationError):
        Provenance.model_validate(synthetic_provenance)


def test_unverified_and_deprecated_are_not_trusted(
    synthetic_provenance: dict[str, object],
) -> None:
    synthetic_provenance.update(
        {"verification_status": "unverified", "verified_at": None}
    )
    assert not Provenance.model_validate(
        synthetic_provenance
    ).is_trusted_for_production()
    synthetic_provenance["verified_at"] = "2026-01-02T00:00:00Z"
    with pytest.raises(ValidationError):
        Provenance.model_validate(synthetic_provenance)
    synthetic_provenance["verification_status"] = "deprecated"
    assert not Provenance.model_validate(
        synthetic_provenance
    ).is_trusted_for_production()
    synthetic_provenance.update(
        {"verification_status": "game_verified", "game_version": "unknown"}
    )
    assert not Provenance.model_validate(
        synthetic_provenance
    ).is_trusted_for_production()


@pytest.mark.parametrize("field", ["updated_at", "verified_at"])
def test_naive_dates_rejected(
    synthetic_provenance: dict[str, object], field: str
) -> None:
    synthetic_provenance[field] = "2026-01-01T00:00:00"
    with pytest.raises(ValidationError):
        Provenance.model_validate(synthetic_provenance)


def test_unknown_fields_and_mutation_rejected(
    synthetic_provenance: dict[str, object],
) -> None:
    extra = deepcopy(synthetic_provenance)
    extra["synthetic-extra"] = True
    with pytest.raises(ValidationError):
        Provenance.model_validate(extra)
    record = Provenance.model_validate(synthetic_provenance)
    with pytest.raises(ValidationError):
        record.dataset_version = "synthetic-other"


@pytest.mark.parametrize(
    "location",
    [
        {},
        {"url": "file:///synthetic"},
        {"local_artifact": "../synthetic"},
        {"url": "https://example.test", "local_artifact": "synthetic/file"},
    ],
)
def test_source_location_validation(location: dict[str, str]) -> None:
    with pytest.raises(ValidationError):
        SourceReference.model_validate(
            {"title": "Synthetic", "retrieved_at": "2026-01-01", **location}
        )


def test_synthetic_identifiers() -> None:
    catalog = TypeAdapter(CatalogId)
    instance = TypeAdapter(InstanceId)
    assert catalog.validate_python("synthetic-general-1") == "synthetic-general-1"
    for invalid in ("", "Synthetic", "-synthetic", "synthetic--id", "synthetic_1"):
        with pytest.raises(ValidationError):
            catalog.validate_python(invalid)
    synthetic_uuid = uuid4()
    synthetic_id = str(synthetic_uuid)
    assert str(instance.validate_python(synthetic_id)) == synthetic_id
    assert instance.validate_python(synthetic_uuid) == synthetic_uuid
    for invalid_instance in (
        synthetic_id.upper(),
        "00000000-0000-1000-8000-000000000000",
        "synthetic",
        synthetic_uuid.bytes,
    ):
        with pytest.raises(ValidationError):
            instance.validate_python(invalid_instance)
