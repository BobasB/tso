import json
from copy import deepcopy
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.schemas.dataset import (
    DATASET_SCHEMA_VERSION,
    Dataset,
    DatasetLoadError,
    dataset_json_schema,
    load_dataset_file,
    load_dataset_json,
)


@pytest.fixture
def provenance() -> dict[str, object]:
    return {
        "dataset_version": "synthetic",
        "game_version": "unknown",
        "source": [],
        "updated_at": "2026-01-01T00:00:00Z",
        "verified_at": None,
        "verification_status": "unverified",
    }


@pytest.fixture
def document(provenance: dict[str, object]) -> dict[str, object]:
    return {
        "schema_version": DATASET_SCHEMA_VERSION,
        "provenance": provenance,
        "generals": [{"id": "general", "name": "General", "provenance": provenance}],
        "talents": [],
        "units": [],
        "abilities": [],
        "rulesets": [],
        "costs": [],
    }


def load(data: object) -> Dataset:
    return load_dataset_json(json.dumps(data))


def test_load_and_file_round_trip(document: dict[str, object], tmp_path: Path) -> None:
    dataset = load(document)
    assert dataset.generals[0].id == "general"
    assert not dataset.is_trusted_for_production()
    path = tmp_path / "dataset.json"
    path.write_text(dataset.model_dump_json(), encoding="utf-8")
    assert load_dataset_file(path) == dataset


@pytest.mark.parametrize("text", ["{", '{"x": NaN}', '"\\ud800" trailing'])
def test_invalid_json(text: str) -> None:
    with pytest.raises(DatasetLoadError) as error:
        load_dataset_json(text)
    assert error.value.category == "invalid_json"


@pytest.mark.parametrize("version", ["0.9.0", "1.0.1", "1.1.0", "2.0.0"])
def test_unsupported_version(document: dict[str, object], version: str) -> None:
    document["schema_version"] = version
    with pytest.raises(DatasetLoadError) as error:
        load(document)
    assert error.value.category == "unsupported_schema"
    assert error.value.details == {
        "file_type": "dataset",
        "supplied": version,
        "supported": DATASET_SCHEMA_VERSION,
    }


@pytest.mark.parametrize("version", ["1.0", "01.0.0", "1.0.0+build", 1, None])
def test_malformed_version(document: dict[str, object], version: object) -> None:
    document["schema_version"] = version
    with pytest.raises(DatasetLoadError) as error:
        load(document)
    assert error.value.category == "invalid_field"


def test_missing_unknown_and_duplicate(document: dict[str, object]) -> None:
    missing = deepcopy(document)
    del missing["schema_version"]
    unknown = deepcopy(document)
    unknown["generals"] = [{"id": "x", "name": "X", "provenance": document["provenance"], "extra": 1}]
    duplicate = deepcopy(document)
    duplicate["generals"] = [document["generals"][0], document["generals"][0]]  # type: ignore[index]
    for data, category in (
        (missing, "missing_field"),
        (unknown, "unknown_field"),
        (duplicate, "duplicate_id"),
    ):
        with pytest.raises(DatasetLoadError) as error:
            load(data)
        assert error.value.category == category


def test_direct_model_rejects_duplicate(document: dict[str, object]) -> None:
    document["generals"] = [document["generals"][0], document["generals"][0]]  # type: ignore[index]
    with pytest.raises(ValidationError):
        Dataset.model_validate(document)


def test_verification_and_incomplete_records(document: dict[str, object]) -> None:
    verified = {
        "dataset_version": "synthetic",
        "game_version": "synthetic-game",
        "source": [{"title": "Synthetic", "retrieved_at": "2026-01-01", "url": "https://example.com"}],
        "updated_at": "2026-01-01T00:00:00Z",
        "verified_at": "2026-01-01T00:00:00Z",
        "verification_status": "game_verified",
    }
    document["provenance"] = verified
    with pytest.raises(DatasetLoadError) as error:
        load(document)
    assert error.value.category == "verification_mismatch"
    document["generals"] = [{"id": "general", "name": "General", "provenance": verified}]
    assert not load(document).is_trusted_for_production()
    document["generals"] = [
        {"id": "general", "name": "General", "army_capacity": 1, "provenance": verified}
    ]
    assert load(document).is_trusted_for_production()
    document["abilities"] = [{"id": "ability", "name": "Ability", "provenance": verified}]
    assert not load(document).is_trusted_for_production()


def test_schema_is_deterministic_and_versioned() -> None:
    first = json.dumps(dataset_json_schema(), sort_keys=True)
    assert first == json.dumps(dataset_json_schema(), sort_keys=True)
    assert dataset_json_schema()["properties"]["schema_version"]["const"] == DATASET_SCHEMA_VERSION  # type: ignore[index]
