import json
from pathlib import Path
from typing import Any

import pytest

from app.schemas.dataset import Dataset, DatasetLoadError, load_dataset_json
from app.schemas.dataset_validation import validate_dataset
from app.schemas.generals import GeneralDefinition, GeneralInstance
from app.schemas.primitives import VerificationStatus

FIXTURES = Path(__file__).parent.parent / "fixtures" / "datasets"
INSTANCE_ID = "00000000-0000-4000-8000-000000000001"


def fixture_data(name: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    base = json.loads((FIXTURES / "valid.json").read_text(encoding="utf-8"))
    scenario = json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))
    header = scenario["header"]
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
    collections = {**base["dataset"], **scenario["dataset"]}
    document = {
        "schema_version": "1.0.0",
        "provenance": provenance,
        **{
            key: [{**record, "provenance": provenance} for record in records]
            for key, records in collections.items()
        },
    }
    return document, scenario.get("instances", base["instances"])


def load_fixture(name: str) -> tuple[Dataset, tuple[GeneralInstance, ...]]:
    document, instances = fixture_data(name)
    return load_dataset_json(json.dumps(document)), tuple(
        GeneralInstance.model_validate(item) for item in instances
    )


def test_fixtures_are_synthetic_and_unverified() -> None:
    for path in FIXTURES.glob("*.json"):
        fixture = json.loads(path.read_text(encoding="utf-8"))
        header = fixture["header"]
        assert header["source"] == "synthetic test data"
        assert header["verification_status"] == "unverified"
        assert header["game_version"] == "unknown"
        assert header["dataset_version"].startswith("synthetic-")
        assert header["open_assumptions"]
        for records in fixture["dataset"].values():
            for record in records:
                assert record["id"].startswith("synthetic-")
                assert "provenance" not in record
                assert all(
                    value.startswith("synthetic-")
                    for value in record.get("ability_ids", [])
                )
                for resource in record.get("resources", []):
                    assert resource["resource_id"].startswith("synthetic-")
                for rule in record.get("rules", []):
                    assert rule["id"].startswith("synthetic-")
                    assert rule.get("formula_id", "synthetic-").startswith("synthetic-")
                    assert rule["audit_state"] != "verified"
                    assert not rule.get("production_usable", False)
        for instance in fixture.get("instances", []):
            assert instance["definition_id"].startswith("synthetic-")
            assert all(
                item["talent_id"].startswith("synthetic-")
                for item in instance["talents"]
            )


def test_valid_fixture_has_no_integrity_errors() -> None:
    dataset, instances = load_fixture("valid")
    report = validate_dataset(dataset, instances)
    assert not report.errors
    assert report.warnings
    assert not report.usable_for_optimization
    assert any(issue.code == "untrusted_provenance" for issue in report.reasons)


@pytest.mark.parametrize(
    ("name", "record_id", "target"),
    [
        ("missing-general", INSTANCE_ID, "synthetic-general"),
        ("missing-talent", INSTANCE_ID, "synthetic-talent"),
        ("missing-ability", "synthetic-unit", "synthetic-ability"),
    ],
)
def test_missing_references(name: str, record_id: str, target: str) -> None:
    dataset, instances = load_fixture(name)
    errors = validate_dataset(dataset, instances).errors
    assert any(
        issue.code == "missing_reference"
        and issue.record_id == record_id
        and target in issue.message
        for issue in errors
    )


def test_multiple_missing_references_are_distinct() -> None:
    dataset, instances = load_fixture("valid")
    dataset = dataset.model_copy(
        update={"generals": (), "talents": (), "abilities": ()}
    )
    errors = validate_dataset(dataset, instances).errors
    assert len([issue for issue in errors if issue.code == "missing_reference"]) == 3


def test_duplicate_instances() -> None:
    dataset, instances = load_fixture("valid")
    changed = instances[0].model_copy(update={"available": False})
    errors = validate_dataset(dataset, (*instances, changed)).errors
    assert any(
        issue.code == "conflicting_duplicate" and issue.record_id == INSTANCE_ID
        for issue in errors
    )


def test_conflicting_duplicates_reported_and_loader_still_rejects() -> None:
    document, _ = fixture_data("conflicting-duplicate")
    with pytest.raises(DatasetLoadError) as error:
        load_dataset_json(json.dumps(document))
    assert error.value.category == "duplicate_id"
    generals = tuple(
        GeneralDefinition.model_validate(item) for item in document["generals"]
    )
    dataset, _ = load_fixture("valid")
    dataset = dataset.model_copy(update={"generals": generals})
    report = validate_dataset(dataset)
    assert any(
        issue.code == "conflicting_duplicate" and issue.record_id == "synthetic-general"
        for issue in report.errors
    )
    identical = dataset.model_copy(update={"generals": (generals[0], generals[0])})
    assert any(
        issue.code == "duplicate_id" for issue in validate_dataset(identical).errors
    )


def test_incomplete_and_conflicting_records() -> None:
    dataset, instances = load_fixture("incomplete")
    report = validate_dataset(dataset, instances)
    assert any(
        issue.code == "incomplete_record" and issue.record_id == "synthetic-general"
        for issue in report.warnings
    )
    assert not report.usable_for_optimization
    dataset, instances = load_fixture("conflicting-rule")
    report = validate_dataset(dataset, instances)
    assert any(
        issue.code == "conflicting_rule" and issue.record_id == "synthetic-ruleset"
        for issue in report.errors
    )
    assert not report.usable_for_optimization


def test_incomplete_content_and_version_mismatches_are_reported() -> None:
    dataset, _ = load_fixture("valid")
    talent = dataset.talents[0].model_copy(update={"effects": ()})
    unit = dataset.units[0].model_copy(update={"category": None})
    ruleset = dataset.rulesets[0].model_copy(update={"rules": ()})
    cost = dataset.costs[0].model_copy(update={"resources": ()})
    provenance = talent.provenance.model_copy(update={"game_version": "other"})
    talent = talent.model_copy(update={"provenance": provenance})
    dataset = dataset.model_copy(
        update={
            "talents": (talent,),
            "units": (unit,),
            "rulesets": (ruleset,),
            "costs": (cost,),
        }
    )
    report = validate_dataset(dataset)
    incomplete_ids = {
        issue.record_id
        for issue in report.warnings
        if issue.code == "incomplete_record"
    }
    assert incomplete_ids == {
        "synthetic-talent",
        "synthetic-unit",
        "synthetic-ability",
        "synthetic-ruleset",
        "synthetic-cost",
    }
    assert any(
        issue.code == "version_mismatch" and issue.record_id == "synthetic-talent"
        for issue in report.warnings
    )
    assert not report.usable_for_optimization


def test_deprecated_references_identify_referrers() -> None:
    dataset, instances = load_fixture("valid")

    def deprecated(record: Any) -> Any:
        return record.model_copy(
            update={
                "provenance": record.provenance.model_copy(
                    update={"verification_status": VerificationStatus.DEPRECATED}
                )
            }
        )

    dataset = dataset.model_copy(
        update={
            "generals": (deprecated(dataset.generals[0]),),
            "talents": (deprecated(dataset.talents[0]),),
            "abilities": (deprecated(dataset.abilities[0]),),
        }
    )
    warnings = validate_dataset(dataset, instances).warnings
    references = [issue for issue in warnings if issue.code == "deprecated_reference"]
    assert [issue.record_id for issue in references] == [
        INSTANCE_ID,
        INSTANCE_ID,
        "synthetic-unit",
    ]


def test_verified_complete_dataset_can_be_usable() -> None:
    document, _ = fixture_data("valid")
    provenance = {
        "dataset_version": "example-v1",
        "game_version": "example-v1",
        "source": [
            {"title": "Test", "retrieved_at": "2026-01-01", "local_artifact": "test"}
        ],
        "updated_at": "2026-01-01T00:00:00Z",
        "verified_at": "2026-01-01T00:00:00Z",
        "verification_status": "game_verified",
    }
    document["provenance"] = provenance
    document["generals"][0]["provenance"] = provenance
    for key in ("talents", "units", "abilities", "rulesets", "costs"):
        document[key] = []
    dataset = load_dataset_json(json.dumps(document))
    report = validate_dataset(dataset)
    assert dataset.is_trusted_for_production()
    assert report.usable_for_optimization
    assert not report.reasons
    incomplete = dataset.model_copy(
        update={
            "generals": (
                dataset.generals[0].model_copy(update={"army_capacity": None}),
            )
        }
    )
    assert not validate_dataset(incomplete).usable_for_optimization
