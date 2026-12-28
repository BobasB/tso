from dataclasses import dataclass
from typing import Literal

from app.schemas.dataset import Dataset
from app.schemas.generals import GeneralInstance
from app.schemas.primitives import (
    MechanicAuditState,
    ProvenancedModel,
    VerificationStatus,
)


@dataclass(frozen=True)
class ValidationIssue:
    severity: Literal["error", "warning"]
    code: str
    record_id: str
    message: str


@dataclass(frozen=True)
class ValidationReport:
    issues: tuple[ValidationIssue, ...]

    @property
    def errors(self) -> tuple[ValidationIssue, ...]:
        return tuple(issue for issue in self.issues if issue.severity == "error")

    @property
    def warnings(self) -> tuple[ValidationIssue, ...]:
        return tuple(issue for issue in self.issues if issue.severity == "warning")

    @property
    def usable_for_optimization(self) -> bool:
        return not self.issues

    @property
    def reasons(self) -> tuple[ValidationIssue, ...]:
        return self.issues


def validate_dataset(
    dataset: Dataset, instances: tuple[GeneralInstance, ...] = ()
) -> ValidationReport:
    issues: list[ValidationIssue] = []

    def add(
        severity: Literal["error", "warning"], code: str, record_id: str, message: str
    ) -> None:
        issues.append(ValidationIssue(severity, code, record_id, message))

    if not dataset.provenance.is_trusted_for_production():
        add(
            "warning",
            "untrusted_provenance",
            "dataset",
            "Dataset provenance is untrusted",
        )
    if dataset.provenance.dataset_version.casefold() == "unknown":
        add(
            "warning",
            "unknown_dataset_version",
            "dataset",
            "Dataset version is unknown",
        )

    collections = (
        dataset.generals,
        dataset.talents,
        dataset.units,
        dataset.abilities,
        dataset.rulesets,
        dataset.costs,
    )
    if not any(collections):
        add("warning", "empty_dataset", "dataset", "Dataset has no records")

    for collection in collections:
        seen: dict[str, ProvenancedModel] = {}
        for record in collection:
            if record.id in seen:
                code = (
                    "conflicting_duplicate"
                    if seen[record.id] != record
                    else "duplicate_id"
                )
                add("error", code, record.id, "Duplicate record ID in collection")
            else:
                seen[record.id] = record
            if not record.provenance.is_trusted_for_production():
                add(
                    "warning",
                    "untrusted_provenance",
                    record.id,
                    "Record provenance is untrusted",
                )
            if (
                record.provenance.dataset_version != dataset.provenance.dataset_version
                or record.provenance.game_version != dataset.provenance.game_version
            ):
                add(
                    "warning",
                    "version_mismatch",
                    record.id,
                    "Record version differs from dataset",
                )

    def reference(
        record_id: str, target_id: str, targets: dict[str, ProvenancedModel], kind: str
    ) -> None:
        target = targets.get(target_id)
        if target is None:
            add("error", "missing_reference", record_id, f"Missing {kind}: {target_id}")
        elif target.provenance.verification_status == VerificationStatus.DEPRECATED:
            add(
                "warning",
                "deprecated_reference",
                record_id,
                f"Deprecated {kind}: {target_id}",
            )

    generals: dict[str, ProvenancedModel] = {item.id: item for item in dataset.generals}
    talents: dict[str, ProvenancedModel] = {item.id: item for item in dataset.talents}
    abilities: dict[str, ProvenancedModel] = {
        item.id: item for item in dataset.abilities
    }
    seen_instances: dict[str, GeneralInstance] = {}
    for instance in instances:
        record_id = str(instance.id)
        if record_id in seen_instances:
            code = (
                "conflicting_duplicate"
                if seen_instances[record_id] != instance
                else "duplicate_id"
            )
            add("error", code, record_id, "Duplicate general instance ID")
        else:
            seen_instances[record_id] = instance
        reference(record_id, instance.definition_id, generals, "general")
        for configuration in instance.talents:
            reference(record_id, configuration.talent_id, talents, "talent")
    for unit in dataset.units:
        for ability_id in unit.ability_ids:
            reference(unit.id, ability_id, abilities, "ability")

    for general in dataset.generals:
        if general.army_capacity is None:
            add(
                "warning",
                "incomplete_record",
                general.id,
                "General capacity is unknown",
            )
    for talent in dataset.talents:
        if not talent.effects:
            add("warning", "incomplete_record", talent.id, "Talent effects are unknown")
    for unit in dataset.units:
        if unit.category is None:
            add("warning", "incomplete_record", unit.id, "Unit category is unknown")
    for ability in dataset.abilities:
        add(
            "warning",
            "incomplete_record",
            ability.id,
            "Ability effects are not modeled",
        )
    for ruleset in dataset.rulesets:
        if not ruleset.rules:
            add("warning", "incomplete_record", ruleset.id, "Ruleset has no rules")
        for rule in ruleset.rules:
            if rule.audit_state == MechanicAuditState.CONFLICTING:
                add(
                    "error",
                    "conflicting_rule",
                    ruleset.id,
                    f"Conflicting rule: {rule.id}",
                )
            elif (
                rule.audit_state != MechanicAuditState.VERIFIED
                or not rule.production_usable
            ):
                add(
                    "warning",
                    "unverified_rule",
                    ruleset.id,
                    f"Unverified rule: {rule.id}",
                )
            if not rule.formula_id:
                add(
                    "warning",
                    "incomplete_record",
                    ruleset.id,
                    f"Missing formula: {rule.id}",
                )
    for cost in dataset.costs:
        if not cost.resources and cost.production_time is None:
            add(
                "warning",
                "incomplete_record",
                cost.id,
                "Cost has no resources or production time",
            )

    return ValidationReport(tuple(issues))
