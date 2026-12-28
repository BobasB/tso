import json
from copy import deepcopy
from itertools import permutations
from typing import Any, cast
from uuid import UUID

import pytest

from app.schemas.dataset import Dataset, load_dataset_json
from app.schemas.profile import (
    PROFILE_SCHEMA_VERSION,
    Profile,
    ProfileImportError,
    export_profile,
    export_profile_json,
    import_profile,
    profile_json_schema,
)


@pytest.fixture
def dataset() -> Dataset:
    provenance: dict[str, Any] = {
        "dataset_version": "synthetic-dataset",
        "game_version": "synthetic-game",
        "source": [],
        "updated_at": "2026-01-01T00:00:00Z",
        "verified_at": None,
        "verification_status": "unverified",
    }
    return load_dataset_json(
        json.dumps(
            {
                "schema_version": "1.0.0",
                "provenance": provenance,
                "generals": [
                    {
                        "id": "synthetic-general",
                        "name": "Synthetic",
                        "provenance": provenance,
                    }
                ],
                "talents": [
                    {
                        "id": f"synthetic-talent-{n}",
                        "name": "Synthetic",
                        "effects": [],
                        "provenance": provenance,
                    }
                    for n in range(3)
                ],
                "units": [],
                "abilities": [],
                "rulesets": [],
                "costs": [],
            }
        )
    )


@pytest.fixture
def document() -> dict[str, Any]:
    return {
        "schema_version": PROFILE_SCHEMA_VERSION,
        "id": str(UUID("00000000-0000-4000-8000-000000000001")),
        "dataset_version": "synthetic-dataset",
        "game_version": "synthetic-game",
        "generals": [
            {
                "id": str(UUID(f"00000000-0000-4000-8000-{n:012d}")),
                "definition_id": "synthetic-general",
                "available": n % 2 == 0,
                "talents": [
                    {"talent_id": "synthetic-talent-2", "level": n},
                    {"talent_id": "synthetic-talent-1", "level": n + 1},
                ],
            }
            for n in range(2, 5)
        ],
    }


def test_round_trip_and_stable_order(
    dataset: Dataset, document: dict[str, Any]
) -> None:
    expected = export_profile_json(import_profile(document, dataset))
    for ordering in permutations(document["generals"]):
        candidate = deepcopy(document)
        candidate["generals"] = list(ordering)
        for general in candidate["generals"]:
            general["talents"].reverse()
        profile = import_profile(candidate, dataset)
        assert export_profile_json(profile) == expected
        assert export_profile_json(import_profile(expected, dataset)) == expected
    result = import_profile(export_profile(import_profile(document, dataset)), dataset)
    assert len({general.id for general in result.generals}) == 3
    assert len({general.talents[0].level for general in result.generals}) == 3


@pytest.mark.parametrize("text", ["{", '{"schema_version": NaN}', "not json"])
def test_invalid_json(dataset: Dataset, text: str) -> None:
    with pytest.raises(ProfileImportError) as error:
        import_profile(text, dataset)
    assert error.value.category == "invalid_json"
    assert error.value.__cause__ is None


@pytest.mark.parametrize("version", ["0.9.0", "1.0.1", "2.0.0"])
def test_unsupported_version(
    dataset: Dataset, document: dict[str, Any], version: str
) -> None:
    document["schema_version"] = version
    with pytest.raises(ProfileImportError) as error:
        import_profile(document, dataset)
    assert error.value.category == "unsupported_schema"
    assert error.value.details == {
        "file_type": "profile",
        "supplied": version,
        "supported": PROFILE_SCHEMA_VERSION,
    }


@pytest.mark.parametrize("version", ["1.0", "01.0.0", "1.0.0+build", None, 1])
def test_malformed_version(
    dataset: Dataset, document: dict[str, Any], version: object
) -> None:
    document["schema_version"] = version
    with pytest.raises(ProfileImportError) as error:
        import_profile(document, dataset)
    assert error.value.category == "invalid_field"


@pytest.mark.parametrize(
    "field", ["schema_version", "id", "dataset_version", "game_version", "generals"]
)
def test_missing_fields(dataset: Dataset, document: dict[str, Any], field: str) -> None:
    del document[field]
    with pytest.raises(ProfileImportError) as error:
        import_profile(document, dataset)
    assert error.value.category == "missing_field"


@pytest.mark.parametrize("nested", [False, True])
def test_unknown_fields(
    dataset: Dataset, document: dict[str, Any], nested: bool
) -> None:
    target = document["generals"][0]["talents"][0] if nested else document
    target["unexpected"] = True
    with pytest.raises(ProfileImportError) as error:
        import_profile(document, dataset)
    assert error.value.category == "unknown_field"
    assert "input" not in cast(list[dict[str, Any]], error.value.details)[0]


@pytest.mark.parametrize("field", ["dataset_version", "game_version"])
def test_version_mismatch(
    dataset: Dataset, document: dict[str, Any], field: str
) -> None:
    expected = document[field]
    document[field] = "synthetic-other"
    with pytest.raises(ProfileImportError) as error:
        import_profile(document, dataset)
    assert error.value.category == "data_version_mismatch"
    assert error.value.details == {
        "field": field,
        "expected": expected,
        "actual": "synthetic-other",
    }


@pytest.mark.parametrize("field", ["definition_id", "talent_id"])
def test_unknown_reference(
    dataset: Dataset, document: dict[str, Any], field: str
) -> None:
    general = document["generals"][0]
    target = general if field == "definition_id" else general["talents"][0]
    target[field] = "synthetic-missing"
    with pytest.raises(ProfileImportError) as error:
        import_profile(document, dataset)
    assert error.value.category == "unknown_reference"
    assert error.value.details == {"field": field, "id": "synthetic-missing"}


def test_duplicate_instances(dataset: Dataset, document: dict[str, Any]) -> None:
    document["generals"].append(deepcopy(document["generals"][0]))
    with pytest.raises(ProfileImportError) as error:
        import_profile(document, dataset)
    assert error.value.category == "duplicate_id"


def test_duplicate_talents(dataset: Dataset, document: dict[str, Any]) -> None:
    talents = document["generals"][0]["talents"]
    talents.append(deepcopy(talents[0]))
    with pytest.raises(ProfileImportError) as error:
        import_profile(document, dataset)
    assert error.value.category == "invalid_field"


def test_versioned_schema() -> None:
    schema = profile_json_schema()
    assert schema == profile_json_schema() == Profile.model_json_schema()
    properties = cast(dict[str, Any], schema["properties"])
    assert properties["schema_version"]["const"] == PROFILE_SCHEMA_VERSION
    assert schema["additionalProperties"] is False
