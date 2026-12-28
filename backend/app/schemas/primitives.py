from datetime import date
from enum import StrEnum
from pathlib import PurePosixPath
from typing import Annotated, Self
from urllib.parse import urlsplit
from uuid import UUID

from pydantic import (
    UUID4,
    AwareDatetime,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    StringConstraints,
    model_validator,
)

NonEmptyString = Annotated[
    str, StringConstraints(strict=True, strip_whitespace=True, min_length=1)
]
CatalogId = Annotated[
    str, StringConstraints(strict=True, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
]


def _canonical_uuid(value: object) -> object:
    if isinstance(value, UUID):
        return value
    if isinstance(value, str):
        try:
            parsed = UUID(value)
        except ValueError as exc:
            raise ValueError("instance ID must be a canonical UUIDv4") from exc
        if str(parsed) == value:
            return value
    raise ValueError("instance ID must be a canonical UUIDv4")


InstanceId = Annotated[UUID4, BeforeValidator(_canonical_uuid)]


class DomainModel(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class VerificationStatus(StrEnum):
    UNVERIFIED = "unverified"
    COMMUNITY_VERIFIED = "community_verified"
    GAME_VERIFIED = "game_verified"
    DEPRECATED = "deprecated"


class MechanicAuditState(StrEnum):
    VERIFIED = "verified"
    PARTIALLY_VERIFIED = "partially_verified"
    UNVERIFIED = "unverified"
    CONFLICTING = "conflicting"


class SourceReference(DomainModel):
    title: NonEmptyString
    retrieved_at: date
    url: NonEmptyString | None = None
    local_artifact: NonEmptyString | None = None
    note: NonEmptyString | None = None

    @model_validator(mode="after")
    def validate_location(self) -> Self:
        if (self.url is None) == (self.local_artifact is None):
            raise ValueError("provide exactly one URL or local artifact")
        if self.url is not None:
            parsed = urlsplit(self.url)
            if parsed.scheme not in ("http", "https") or not parsed.hostname:
                raise ValueError("source URL must be an HTTP(S) URL")
        if self.local_artifact is not None:
            path = PurePosixPath(self.local_artifact)
            if path.is_absolute() or ".." in path.parts or "\\" in self.local_artifact:
                raise ValueError(
                    "local artifact must be a relative path without traversal"
                )
        return self


class Provenance(DomainModel):
    dataset_version: NonEmptyString
    game_version: NonEmptyString
    source: tuple[SourceReference, ...]
    updated_at: AwareDatetime
    verified_at: AwareDatetime | None
    verification_status: VerificationStatus

    @model_validator(mode="after")
    def validate_verification(self) -> Self:
        if self.verification_status in (
            VerificationStatus.COMMUNITY_VERIFIED,
            VerificationStatus.GAME_VERIFIED,
        ):
            if not self.source or self.verified_at is None:
                raise ValueError("verified records require a source and verified_at")
        elif (
            self.verification_status == VerificationStatus.UNVERIFIED
            and self.verified_at is not None
        ):
            raise ValueError("unverified records cannot have verified_at")
        return self

    def is_trusted_for_production(self) -> bool:
        return (
            self.verification_status
            in (VerificationStatus.COMMUNITY_VERIFIED, VerificationStatus.GAME_VERIFIED)
            and bool(self.source)
            and self.verified_at is not None
            and self.game_version.casefold() != "unknown"
        )


class ProvenancedModel(DomainModel):
    provenance: Provenance
