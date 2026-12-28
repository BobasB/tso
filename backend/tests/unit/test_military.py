from copy import deepcopy

import pytest
from pydantic import ValidationError

from app.schemas.military import (
    CombatAbility,
    EconomicCost,
    MilitaryUnit,
    Ruleset,
    UnitQuantityState,
)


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
def synthetic_records(
    synthetic_provenance: dict[str, object],
) -> dict[str, dict[str, object]]:
    return {
        "ability": {
            "id": "synthetic-ability",
            "name": "Synthetic ability",
            "provenance": synthetic_provenance,
        },
        "unit": {
            "id": "synthetic-unit",
            "name": "Synthetic unit",
            "category": None,
            "ability_ids": ["synthetic-unknown-ability"],
            "provenance": synthetic_provenance,
        },
        "ruleset": {
            "id": "synthetic-ruleset",
            "rules": [
                {
                    "id": "synthetic-rule",
                    "formula_id": "synthetic-formula",
                    "audit_state": "unverified",
                }
            ],
            "provenance": synthetic_provenance,
        },
        "cost": {
            "resources": [{"resource_id": "synthetic-resource", "quantity": 2}],
            "alternative_scarcity_cost": 1.5,
            "production_time": {"seconds": 2.5, "building_context": "synthetic"},
            "provenance": synthetic_provenance,
        },
    }


@pytest.mark.parametrize(
    ("name", "model", "fields"),
    [
        ("ability", CombatAbility, ("id", "name", "provenance")),
        ("unit", MilitaryUnit, ("id", "name", "category", "provenance")),
        ("ruleset", Ruleset, ("id", "rules", "provenance")),
        ("cost", EconomicCost, ("provenance",)),
    ],
)
def test_synthetic_records_required_fields_and_round_trip(
    synthetic_records: dict[str, dict[str, object]],
    name: str,
    model: type[CombatAbility | MilitaryUnit | Ruleset | EconomicCost],
    fields: tuple[str, ...],
) -> None:
    record = model.model_validate(synthetic_records[name])
    assert model.model_validate_json(record.model_dump_json()) == record
    for field in fields:
        incomplete = deepcopy(synthetic_records[name])
        del incomplete[field]
        with pytest.raises(ValidationError):
            model.model_validate(incomplete)
    with pytest.raises(ValidationError):
        model.model_validate({**synthetic_records[name], "synthetic_extra": True})


@pytest.mark.parametrize(
    "state", ["verified", "partially_verified", "unverified", "conflicting"]
)
def test_rule_audit_state_is_explicit(
    synthetic_records: dict[str, dict[str, object]], state: str
) -> None:
    data = synthetic_records["ruleset"]
    data["rules"] = [{"id": "synthetic-rule", "audit_state": state}]
    ruleset = Ruleset.model_validate(data)
    assert ruleset.rules[0].audit_state == state
    assert not ruleset.rules[0].production_usable
    data["rules"] = [
        {"id": "synthetic-rule", "audit_state": state, "production_usable": True}
    ]
    if state == "verified":
        assert Ruleset.model_validate(data).rules[0].production_usable
    else:
        with pytest.raises(ValidationError):
            Ruleset.model_validate(data)


@pytest.mark.parametrize(
    "rules",
    [
        [{"id": "synthetic-rule"}],
        [{"id": "synthetic-rule", "audit_state": "synthetic-unknown"}],
        [
            {"id": "synthetic-rule", "audit_state": "verified"},
            {"id": "synthetic-rule", "audit_state": "conflicting"},
        ],
    ],
)
def test_invalid_rules_rejected(
    synthetic_records: dict[str, dict[str, object]], rules: object
) -> None:
    synthetic_records["ruleset"]["rules"] = rules
    with pytest.raises(ValidationError):
        Ruleset.model_validate(synthetic_records["ruleset"])


@pytest.mark.parametrize(
    "field", ["availability", "initial", "assigned", "losses", "survivors"]
)
@pytest.mark.parametrize("value", [-1, True, 1.5, "2"])
def test_invalid_quantities_rejected(field: str, value: object) -> None:
    with pytest.raises(ValidationError):
        UnitQuantityState.model_validate({field: value})


@pytest.mark.parametrize("bound", ["availability", "initial"])
def test_assignment_cannot_exceed_known_bound(bound: str) -> None:
    with pytest.raises(ValidationError):
        UnitQuantityState.model_validate({bound: 1, "assigned": 2})
    assert UnitQuantityState.model_validate({bound: 2, "assigned": 2}).assigned == 2
    assert UnitQuantityState(assigned=2).assigned == 2


def test_quantity_state_round_trip(
    synthetic_records: dict[str, dict[str, object]],
) -> None:
    state = UnitQuantityState.model_validate(
        {
            "availability": 5,
            "initial": 4,
            "assigned": 3,
            "losses": 2,
            "survivors": 1,
            "loss_cost": synthetic_records["cost"],
        }
    )
    assert UnitQuantityState.model_validate_json(state.model_dump_json()) == state


def test_cost_optional_parts_and_inherited_provenance(
    synthetic_provenance: dict[str, object],
) -> None:
    cost = EconomicCost.model_validate({"provenance": synthetic_provenance})
    assert cost.resources == ()
    assert cost.alternative_scarcity_cost is None
    assert cost.production_time is None


@pytest.mark.parametrize(
    "parts",
    [
        {"resources": [{"resource_id": "synthetic-resource", "quantity": -1}]},
        {"alternative_scarcity_cost": -1},
        {"alternative_scarcity_cost": float("nan")},
        {"production_time": {"seconds": -1}},
        {"production_time": {"seconds": float("inf")}},
        {
            "resources": [
                {"resource_id": "synthetic-resource", "quantity": 1},
                {"resource_id": "synthetic-resource", "quantity": 2},
            ]
        },
    ],
)
def test_invalid_cost_parts_rejected(
    synthetic_provenance: dict[str, object], parts: dict[str, object]
) -> None:
    with pytest.raises(ValidationError):
        EconomicCost.model_validate({"provenance": synthetic_provenance, **parts})
