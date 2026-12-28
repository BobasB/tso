from copy import deepcopy
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas.generals import GeneralDefinition, GeneralInstance, TalentDefinition


@pytest.fixture
def synthetic_provenance() -> dict[str, object]:
    return {
        "dataset_version": "synthetic-dataset",
        "game_version": "unknown",
        "source": [],
        "updated_at": "2026-01-01T00:00:00Z",
        "verified_at": None,
        "verification_status": "unverified",
    }


@pytest.fixture
def synthetic_general(synthetic_provenance: dict[str, object]) -> dict[str, object]:
    return {
        "id": "synthetic-general",
        "name": "Synthetic general",
        "provenance": synthetic_provenance,
    }


@pytest.fixture
def synthetic_talent(synthetic_provenance: dict[str, object]) -> dict[str, object]:
    return {
        "id": "synthetic-talent",
        "name": "Synthetic talent",
        "provenance": synthetic_provenance,
        "effects": [
            {"kind": "additive", "target": "army_capacity", "amount": 1.5},
            {"kind": "multiplicative", "target": "army_capacity", "factor": 1.1},
        ],
    }


def test_synthetic_definitions_round_trip(
    synthetic_general: dict[str, object], synthetic_talent: dict[str, object]
) -> None:
    general = GeneralDefinition.model_validate(synthetic_general)
    talent = TalentDefinition.model_validate(synthetic_talent)
    assert GeneralDefinition.model_validate_json(general.model_dump_json()) == general
    assert TalentDefinition.model_validate_json(talent.model_dump_json()) == talent


@pytest.mark.parametrize("field", ["id", "name", "provenance"])
def test_general_required_fields(
    synthetic_general: dict[str, object], field: str
) -> None:
    del synthetic_general[field]
    with pytest.raises(ValidationError):
        GeneralDefinition.model_validate(synthetic_general)


@pytest.mark.parametrize("field", ["id", "name", "provenance", "effects"])
def test_talent_required_fields(
    synthetic_talent: dict[str, object], field: str
) -> None:
    del synthetic_talent[field]
    with pytest.raises(ValidationError):
        TalentDefinition.model_validate(synthetic_talent)


@pytest.mark.parametrize(
    "effect",
    [
        {"kind": "synthetic-unknown", "target": "army_capacity", "amount": 1},
        {"kind": "additive", "target": "synthetic-unknown", "amount": 1},
        {"kind": "additive", "target": "army_capacity", "amount": "1"},
        {"kind": "additive", "target": "army_capacity", "amount": float("nan")},
        {
            "kind": "additive",
            "target": "army_capacity",
            "amount": 1,
            "code": "synthetic",
        },
    ],
)
def test_invalid_effects_rejected(
    synthetic_talent: dict[str, object], effect: object
) -> None:
    synthetic_talent["effects"] = [effect]
    with pytest.raises(ValidationError):
        TalentDefinition.model_validate(synthetic_talent)


def test_instances_are_independent_and_immutable() -> None:
    source = [{"talent_id": "synthetic-talent", "level": 1}]
    first_data = {
        "id": str(uuid4()),
        "definition_id": "synthetic-general",
        "talents": source,
        "available": True,
    }
    second_data = {
        **first_data,
        "id": str(uuid4()),
        "talents": [{"talent_id": "synthetic-talent", "level": 2}],
    }
    first = GeneralInstance.model_validate(first_data)
    second = GeneralInstance.model_validate(second_data)
    source[0]["level"] = 3
    assert first.id != second.id
    assert first.definition_id == second.definition_id
    assert first.talents[0].level == 1
    assert second.talents[0].level == 2
    with pytest.raises(ValidationError):
        first.talents[0].level = 4
    assert GeneralInstance.model_validate_json(first.model_dump_json()) == first


def test_instance_rejects_duplicate_and_missing_talent_ids() -> None:
    data: dict[str, object] = {
        "id": str(uuid4()),
        "definition_id": "synthetic-general",
        "available": True,
        "talents": [
            {"talent_id": "synthetic-talent", "level": 1},
            {"talent_id": "synthetic-talent", "level": 2},
        ],
    }
    with pytest.raises(ValidationError):
        GeneralInstance.model_validate(data)
    missing = deepcopy(data)
    missing["talents"] = [{"level": 1}]
    with pytest.raises(ValidationError):
        GeneralInstance.model_validate(missing)
    for field in ("id", "definition_id", "talents", "available"):
        incomplete = deepcopy(data)
        del incomplete[field]
        with pytest.raises(ValidationError):
            GeneralInstance.model_validate(incomplete)
