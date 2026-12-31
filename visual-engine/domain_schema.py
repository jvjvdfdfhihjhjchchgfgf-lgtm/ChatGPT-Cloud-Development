"""Versioned, strict JSON-compatible domain models for visual-engine.

These models are additive to the legacy seed loader: old seed records are not
silently promoted or rewritten. A migration must supply the missing evidence and
quality fields explicitly before constructing a formal Asset.
"""
from dataclasses import MISSING, asdict, dataclass, field, fields
from datetime import date, datetime
import math
import re
from typing import Any, ClassVar

SCHEMA_VERSION = 1
QUALITY_STATUSES = {"candidate", "researched", "verified", "approved", "deprecated", "rejected"}
EVIDENCE_LEVELS = {"unverified", "source_documented", "reviewed", "verified", "original_design", "derived"}
TASK_STATUSES = {"pending", "running", "paused", "completed", "failed", "cancelled"}
SOURCE_STATUSES = {"not_checked", "accessible", "access_failed", "reviewed", "verified", "stale"}
EVALUATION_METHODS = {"deterministic_rule", "lexical_statistical", "model", "human"}


class ModelError(ValueError):
    """Invalid model input with a field-oriented message."""


def _text(value: Any, path: str, *, optional=False) -> None:
    if optional and value is None:
        return
    if not isinstance(value, str) or not value.strip():
        raise ModelError(f"{path}: expected non-empty string")


def _strings(value: Any, path: str, *, unique=False) -> None:
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ModelError(f"{path}: expected a list of non-empty strings")
    if unique and len(set(value)) != len(value):
        raise ModelError(f"{path}: duplicate values")


def _json_value(value: Any) -> bool:
    if value is None or isinstance(value, (str, bool, int)):
        return True
    if isinstance(value, float):
        return math.isfinite(value)
    if isinstance(value, list):
        return all(_json_value(item) for item in value)
    if isinstance(value, dict):
        return all(isinstance(key, str) and bool(key) and _json_value(item) for key, item in value.items())
    return False


def _mapping(value: Any, path: str) -> None:
    if not isinstance(value, dict) or not _json_value(value):
        raise ModelError(f"{path}: expected a JSON-compatible object with string keys")


def _score(value: Any, path: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= 1:
        raise ModelError(f"{path}: expected a finite number in [0, 1]")


def _timestamp(value: Any, path: str, *, optional=False) -> None:
    if optional and value is None:
        return
    _text(value, path)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ModelError(f"{path}: expected ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise ModelError(f"{path}: timestamp must include a timezone")


def _schema(value: Any, path: str) -> None:
    if type(value) is not int or value != SCHEMA_VERSION:
        raise ModelError(f"{path}: expected schema version {SCHEMA_VERSION}")


@dataclass
class StrictModel:
    """Common strict constructor and deterministic JSON-compatible exporter."""
    _model_marker: ClassVar[bool] = True

    @classmethod
    def from_dict(cls, value: Any):
        if not isinstance(value, dict):
            raise ModelError(f"{cls.__name__}: expected object")
        declared = {item.name: item for item in fields(cls) if not item.name.startswith("_")}
        extra = set(value) - set(declared)
        missing = {
            name for name, item in declared.items()
            if name not in value and item.default is MISSING and item.default_factory is MISSING
        }
        problems = []
        if missing:
            problems.append(f"missing fields: {', '.join(sorted(missing))}")
        if extra:
            problems.append(f"unknown fields: {', '.join(sorted(extra))}")
        if problems:
            raise ModelError(f"{cls.__name__}: " + "; ".join(problems))
        try:
            return cls(**value)
        except TypeError as exc:
            raise ModelError(f"{cls.__name__}: {exc}") from exc

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Source(StrictModel):
    source_id: str
    title: str
    source_type: str
    source_url_or_identifier: str
    accessed_at: str
    verification_status: str = "not_checked"
    author_or_organization: str | None = None
    publication_date: str | None = None
    relevant_claims: list[str] = field(default_factory=list)
    license_or_usage_note: str | None = None
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self):
        for name in ("source_id", "title", "source_type", "source_url_or_identifier"):
            _text(getattr(self, name), f"Source.{name}")
        _url_or_identifier(self.source_url_or_identifier, "Source.source_url_or_identifier")
        _timestamp(self.accessed_at, "Source.accessed_at")
        _text(self.author_or_organization, "Source.author_or_organization", optional=True)
        _text(self.license_or_usage_note, "Source.license_or_usage_note", optional=True)
        if self.publication_date is not None:
            _text(self.publication_date, "Source.publication_date")
            try:
                date.fromisoformat(self.publication_date)
            except ValueError as exc:
                raise ModelError("Source.publication_date: expected ISO-8601 date") from exc
        _strings(self.relevant_claims, "Source.relevant_claims")
        if self.verification_status not in SOURCE_STATUSES:
            raise ModelError("Source.verification_status: unsupported status")
        _schema(self.schema_version, "Source.schema_version")


RESEARCH_TEXT_FIELDS = (
    "fact", "fact_status", "mechanism", "mechanism_status", "creative_translation",
    "structural_rule", "limits", "visual_feature_origin", "source_asset_id",
    "source_url", "source_attribution",
)
RESEARCH_FIELDS = set(RESEARCH_TEXT_FIELDS) | {"visual_atoms", "source_licenses", "domain_assignment"}
REVIEW_TEXT_FIELDS = (
    "review_scope", "mapping_review_status", "reviewer", "reviewer_kind", "decision_id",
    "batch_id", "manifest_hash", "enrichment_review_status", "notice",
)
REVIEW_FIELDS = set(REVIEW_TEXT_FIELDS) | {
    "full_review", "sample_rate", "reviewed_fields", "enrichment_fields", "accepted_at",
}


def _url_or_identifier(value: str, path: str) -> None:
    """Reject non-http(s) URL schemes; bare identifiers without schemes stay allowed."""
    if "://" in value:
        scheme = value.split("://", 1)[0].casefold()
        if scheme not in ("http", "https"):
            raise ModelError(f"{path}: URL scheme must be http or https, got {scheme!r}")
    elif re.fullmatch(r"[a-zA-Z][a-zA-Z0-9+.-]*:.*", value) and ":" in value:
        scheme = value.split(":", 1)[0].casefold()
        if scheme not in ("http", "https"):
            raise ModelError(f"{path}: URL scheme must be http or https, got {scheme!r}")
    elif any(ch.isspace() for ch in value):
        raise ModelError(f"{path}: identifier must not contain whitespace")


def _optional_str(value: Any, path: str) -> None:
    if not isinstance(value, str):
        raise ModelError(f"{path}: expected string")


def _text_list(value: Any, path: str) -> None:
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise ModelError(f"{path}: expected a list of strings")


def _research(value: Any) -> None:
    _mapping(value, "Asset.research")
    unknown = set(value) - RESEARCH_FIELDS
    if unknown:
        raise ModelError(f"Asset.research: unknown fields: {', '.join(sorted(unknown))}")
    for key in RESEARCH_TEXT_FIELDS:
        if key in value:
            _optional_str(value[key], f"Asset.research.{key}")
    if "visual_atoms" in value:
        _strings(value["visual_atoms"], "Asset.research.visual_atoms")
    if "source_licenses" in value:
        _text_list(value["source_licenses"], "Asset.research.source_licenses")
    if "domain_assignment" in value:
        _mapping(value["domain_assignment"], "Asset.research.domain_assignment")


def _review(value: Any) -> None:
    _mapping(value, "Asset.review")
    unknown = set(value) - REVIEW_FIELDS
    if unknown:
        raise ModelError(f"Asset.review: unknown fields: {', '.join(sorted(unknown))}")
    for key in REVIEW_TEXT_FIELDS:
        if key in value:
            _optional_str(value[key], f"Asset.review.{key}")
    if "accepted_at" in value:
        _timestamp(value["accepted_at"], "Asset.review.accepted_at")
    if "full_review" in value and type(value["full_review"]) is not bool:
        raise ModelError("Asset.review.full_review: expected boolean")
    if "sample_rate" in value:
        _score(value["sample_rate"], "Asset.review.sample_rate")
    for key in ("reviewed_fields", "enrichment_fields"):
        if key in value:
            _text_list(value[key], f"Asset.review.{key}")


@dataclass
class Asset(StrictModel):
    asset_id: str
    canonical_name: str
    language: str
    domain: str
    asset_type: str
    definition: str
    visual_description: str
    visual_features: list[str]
    dimension_tags: list[str]
    usage_scenarios: list[str]
    combination_rules: list[str]
    incompatibilities: list[str]
    related_assets: list[str]
    source_refs: list[str]
    evidence_level: str
    confidence: float
    quality_status: str
    created_at: str
    updated_at: str
    aliases: list[str] = field(default_factory=list)
    subdomain: str | None = None
    physical_properties: dict = field(default_factory=dict)
    aesthetic_properties: dict = field(default_factory=dict)
    research: dict = field(default_factory=dict)
    review: dict = field(default_factory=dict)
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self):
        for name in ("asset_id", "canonical_name", "language", "domain", "asset_type", "definition", "visual_description"):
            _text(getattr(self, name), f"Asset.{name}")
        for name in ("visual_features", "dimension_tags", "usage_scenarios", "combination_rules", "incompatibilities", "related_assets", "source_refs", "aliases"):
            _strings(getattr(self, name), f"Asset.{name}", unique=name in {"related_assets", "source_refs"})
        _text(self.subdomain, "Asset.subdomain", optional=True)
        _mapping(self.physical_properties, "Asset.physical_properties")
        _mapping(self.aesthetic_properties, "Asset.aesthetic_properties")
        _research(self.research)
        _review(self.review)
        if self.evidence_level not in EVIDENCE_LEVELS:
            raise ModelError("Asset.evidence_level: unsupported level")
        _score(self.confidence, "Asset.confidence")
        if self.quality_status not in QUALITY_STATUSES:
            raise ModelError("Asset.quality_status: unsupported status")
        _timestamp(self.created_at, "Asset.created_at")
        _timestamp(self.updated_at, "Asset.updated_at")
        _schema(self.schema_version, "Asset.schema_version")


@dataclass
class Dimension(StrictModel):
    dimension_id: str
    name: str
    definition: str
    option_values: list[str]
    related_assets: list[str]
    compatibility_rules: list[str]
    conflict_rules: list[str]
    weight: float
    combination_limits: dict
    typical_applications: list[str]
    schema_version: int = SCHEMA_VERSION
    lexical_cues: list[str] = field(default_factory=list)

    def __post_init__(self):
        for name in ("dimension_id", "name", "definition"):
            _text(getattr(self, name), f"Dimension.{name}")
        for name in ("option_values", "related_assets", "compatibility_rules", "conflict_rules", "typical_applications", "lexical_cues"):
            _strings(getattr(self, name), f"Dimension.{name}")
        _score(self.weight, "Dimension.weight")
        _mapping(self.combination_limits, "Dimension.combination_limits")
        _schema(self.schema_version, "Dimension.schema_version")


@dataclass
class Concept(StrictModel):
    concept_id: str
    title: str
    core_idea: str
    narrative: str
    asset_ids: list[str]
    dimension_configuration: dict
    cross_domain_logic: str
    visual_signature: str
    originality_notes: str
    target_market: str
    output_prompt: str
    evaluation: dict = field(default_factory=dict)
    provenance: dict = field(default_factory=dict)
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self):
        for name in ("concept_id", "title", "core_idea", "narrative", "cross_domain_logic", "visual_signature", "originality_notes", "target_market", "output_prompt"):
            _text(getattr(self, name), f"Concept.{name}")
        _strings(self.asset_ids, "Concept.asset_ids", unique=True)
        _mapping(self.dimension_configuration, "Concept.dimension_configuration")
        _mapping(self.evaluation, "Concept.evaluation")
        _mapping(self.provenance, "Concept.provenance")
        _schema(self.schema_version, "Concept.schema_version")


@dataclass
class DirectorPlan(StrictModel):
    subject: str
    composition: str
    camera: str
    perspective: str
    lighting: str
    material: str
    color: str
    atmosphere: str
    scale: str
    motion: str
    visual_hierarchy: str
    style_constraints: list[str]
    output_format: str
    negative_constraints: list[str]
    generation_model_adaptation: dict = field(default_factory=dict)
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self):
        for name in ("subject", "composition", "camera", "perspective", "lighting", "material", "color", "atmosphere", "scale", "motion", "visual_hierarchy", "output_format"):
            _text(getattr(self, name), f"DirectorPlan.{name}")
        _strings(self.style_constraints, "DirectorPlan.style_constraints")
        _strings(self.negative_constraints, "DirectorPlan.negative_constraints")
        _mapping(self.generation_model_adaptation, "DirectorPlan.generation_model_adaptation")
        _schema(self.schema_version, "DirectorPlan.schema_version")


@dataclass
class EvaluationCriterion(StrictModel):
    score: float
    rationale: str
    issues: list[str]
    evidence: list[str]
    suggestions: list[str]
    method: str
    confidence: float
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self):
        _score(self.score, "EvaluationCriterion.score")
        for name in ("rationale", "method"):
            _text(getattr(self, name), f"EvaluationCriterion.{name}")
        for name in ("issues", "evidence", "suggestions"):
            _strings(getattr(self, name), f"EvaluationCriterion.{name}")
        if self.method not in EVALUATION_METHODS:
            raise ModelError("EvaluationCriterion.method: unsupported method")
        _score(self.confidence, "EvaluationCriterion.confidence")
        _schema(self.schema_version, "EvaluationCriterion.schema_version")


@dataclass
class EvaluationResult(StrictModel):
    evaluation_id: str
    target_id: str
    target_type: str
    criteria: dict[str, EvaluationCriterion]
    overall_score: float
    method: str
    confidence: float
    created_at: str
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self):
        for name in ("evaluation_id", "target_id", "target_type"):
            _text(getattr(self, name), f"EvaluationResult.{name}")
        if not isinstance(self.criteria, dict) or any(not isinstance(name, str) or not name for name in self.criteria):
            raise ModelError("EvaluationResult.criteria: expected an object with string keys")
        for name, result in self.criteria.items():
            if not isinstance(name, str) or not isinstance(result, EvaluationCriterion):
                raise ModelError("EvaluationResult.criteria: values must be EvaluationCriterion")
        _score(self.overall_score, "EvaluationResult.overall_score")
        if self.method not in EVALUATION_METHODS:
            raise ModelError("EvaluationResult.method: unsupported method")
        _score(self.confidence, "EvaluationResult.confidence")
        _timestamp(self.created_at, "EvaluationResult.created_at")
        _schema(self.schema_version, "EvaluationResult.schema_version")

    @classmethod
    def from_dict(cls, value: Any):
        if not isinstance(value, dict):
            raise ModelError("EvaluationResult: expected object")
        parsed = dict(value)
        criteria = parsed.get("criteria")
        if isinstance(criteria, dict):
            parsed["criteria"] = {
                name: item if isinstance(item, EvaluationCriterion) else EvaluationCriterion.from_dict(item)
                for name, item in criteria.items()
            }
        return super().from_dict(parsed)

    def to_dict(self) -> dict:
        result = asdict(self)
        return result


@dataclass
class Task(StrictModel):
    task_id: str
    task_type: str
    status: str
    payload: dict
    progress: float
    started_at: str | None = None
    completed_at: str | None = None
    retry_count: int = 0
    checkpoint: dict = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    created_at: str | None = None
    updated_at: str | None = None
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self):
        _text(self.task_id, "Task.task_id")
        _text(self.task_type, "Task.task_type")
        if self.status not in TASK_STATUSES:
            raise ModelError("Task.status: unsupported status")
        _mapping(self.payload, "Task.payload")
        _score(self.progress, "Task.progress")
        _timestamp(self.started_at, "Task.started_at", optional=True)
        _timestamp(self.completed_at, "Task.completed_at", optional=True)
        if type(self.retry_count) is not int or self.retry_count < 0:
            raise ModelError("Task.retry_count: expected non-negative integer")
        _mapping(self.checkpoint, "Task.checkpoint")
        _strings(self.errors, "Task.errors")
        _timestamp(self.created_at, "Task.created_at", optional=True)
        _timestamp(self.updated_at, "Task.updated_at", optional=True)
        _schema(self.schema_version, "Task.schema_version")
