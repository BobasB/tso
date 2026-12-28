import json
from pathlib import Path
from typing import Any

import pytest

from app.schemas import (
    DATASET_SCHEMA_VERSION,
    PROFILE_SCHEMA_VERSION,
    Dataset,
    DatasetLoadError,
    ProfileImportError,
    export_profile_json,
    import_profile,
    load_dataset_json,
    validate_dataset,
)

FIXTURE = Path(__file__).parent.parent / "fixtures" / "datasets" / "valid.json"


@pytest.fixture
def synthetic_documents() -> tuple[dict[str, Any], dict[str, Any]]:
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    header = fixture["header"]
    provenance = {
        "dataset_version": header["dataset_version"],
        "game_version": header["game_version"],
        "source": [
            {
                "title": header["source"],
                "retrieved_at": "2026-01-01",
                "local_artifact": "synthetic-test-data",
            }
        ],
        "updated_at": "2026-01-01T00:00:00Z",
        "verified_at": None,
        "verification_status": header["verification_status"],
    }
    dataset = {
        "schema_version": DATASET_SCHEMA_VERSION,
        "provenance": provenance,
        **{
            key: [{**record, "provenance": provenance} for record in records]
            for key, records in fixture["dataset"].items()
        },
    }
    instance = fixture["instances"][0]
    profile = {
        "schema_version": PROFILE_SCHEMA_VERSION,
        "id": "00000000-0000-4000-8000-000000000003",
        "dataset_version": header["dataset_version"],
        "game_version": header["game_version"],
        "generals": [
            instance,
            {
                **instance,
                "id": "00000000-0000-4000-8000-000000000002",
                "talents": [{"talent_id": "synthetic-talent", "level": 2}],
            },
        ],
    }
    return dataset, profile


def test_synthetic_dataset_profile_round_trip(
    synthetic_documents: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    dataset_document, profile_document = synthetic_documents
    dataset: Dataset = load_dataset_json(json.dumps(dataset_document))
    assert not validate_dataset(dataset).errors
    profile = import_profile(profile_document, dataset)
    report = validate_dataset(dataset, profile.generals)
    assert not report.errors
    assert not dataset.is_trusted_for_production()
    assert not report.usable_for_optimization
    assert any(issue.code == "untrusted_provenance" for issue in report.reasons)

    exported = export_profile_json(profile)
    restored = import_profile(exported, dataset)
    assert restored == profile.model_copy(
        update={"generals": tuple(sorted(profile.generals, key=lambda g: str(g.id)))}
    )
    assert export_profile_json(restored) == exported
    assert {general.talents[0].level for general in restored.generals} == {1, 2}


def test_incompatible_versions_are_rejected(
    synthetic_documents: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    dataset_document, profile_document = synthetic_documents
    dataset = load_dataset_json(json.dumps(dataset_document))
    profile_document["dataset_version"] = "synthetic-other"
    with pytest.raises(ProfileImportError) as error:
        import_profile(profile_document, dataset)
    assert error.value.category == "data_version_mismatch"

    dataset_document["schema_version"] = "2.0.0"
    with pytest.raises(DatasetLoadError) as dataset_error:
        load_dataset_json(json.dumps(dataset_document))
    assert dataset_error.value.category == "unsupported_schema"
