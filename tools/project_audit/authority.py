from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional


PROJECT_LINK_COMPATIBILITY = {
    "depends_on": frozenset({("work", "work")}),
    "authorized_by": frozenset({("work", "decisions")}),
    "implemented_in": frozenset({("work", "file")}),
    "verified_by": frozenset({("work", "test"), ("work", "fixtures")}),
    "evidenced_by": frozenset({("work", "evidence")}),
    "sourced_from": frozenset({("decisions", "file")}),
    "documented_in": frozenset({("decisions", "file")}),
}


def project_link_validation_code(record: dict[str, object]) -> Optional[str]:
    relation = record.get("relation")
    if not isinstance(relation, str) or relation not in PROJECT_LINK_COMPATIBILITY:
        return "PROJECT_LINK_RELATION_INVALID"
    pair = (record.get("source_kind"), record.get("target_kind"))
    if pair not in PROJECT_LINK_COMPATIBILITY[relation]:
        return "PROJECT_LINK_RELATION_INCOMPATIBLE"
    return None


class AuthorityError(ValueError):
    """A requested project resource is outside the registered authority."""


@dataclass(frozen=True)
class ResourcePolicy:
    kind: str
    path: str
    format: str
    id_field: str
    collection: Optional[str]
    mutable_fields: frozenset[str]
    commands: frozenset[str]
    max_bytes: int = 1_048_576
    archival: str = "forbidden"


class AuthorityRegistry:
    def __init__(self, policies: Iterable[ResourcePolicy]):
        policy_list = tuple(policies)
        self._policies = {policy.kind: policy for policy in policy_list}
        if len(self._policies) != len(policy_list):
            raise AuthorityError("RESOURCE_KIND_DUPLICATED")

    def policy(self, kind: str) -> ResourcePolicy:
        try:
            return self._policies[kind]
        except KeyError as error:
            raise AuthorityError("RESOURCE_KIND_NOT_REGISTERED") from error


def default_authority_registry() -> AuthorityRegistry:
    command_center_path = "docs/production/project-command-center.json"
    return AuthorityRegistry(
        (
            ResourcePolicy(
                kind="work",
                path="docs/production/dependency-register.csv",
                format="csv",
                id_field="work_id",
                collection=None,
                mutable_fields=frozenset(
                    {
                        "deliverable",
                        "owner",
                        "reviewer",
                        "depends_on",
                        "blocks",
                        "milestone",
                        "estimated_person_days",
                        "status",
                        "cut_fallback",
                    }
                ),
                commands=frozenset(
                    {"work.create", "work.update", "work.transition"}
                ),
            ),
            ResourcePolicy(
                kind="decisions",
                path="docs/production/decision-log.csv",
                format="csv",
                id_field="decision_id",
                collection=None,
                mutable_fields=frozenset(
                    {
                        "status",
                        "category",
                        "title",
                        "decision",
                        "rule_class",
                        "owner",
                        "reviewer",
                        "source_artifact",
                        "approved_at",
                        "changes_decision_id",
                    }
                ),
                commands=frozenset({"decision.append"}),
            ),
            ResourcePolicy(
                kind="scope",
                path="docs/production/scope-register.csv",
                format="csv",
                id_field="scope_id",
                collection=None,
                mutable_fields=frozenset(
                    {
                        "status",
                        "item",
                        "release",
                        "reason",
                        "replacement_required",
                        "owner",
                        "reviewer",
                        "decision_id",
                    }
                ),
                commands=frozenset({"scope.append_or_transition"}),
            ),
            ResourcePolicy(
                kind="research",
                path="docs/research/research-register.csv",
                format="csv",
                id_field="research_id",
                collection=None,
                mutable_fields=frozenset(
                    {
                        "question",
                        "source_url",
                        "source_type",
                        "published_or_updated",
                        "accessed_at",
                        "finding",
                        "product_implication",
                        "owner",
                        "reviewer",
                        "status",
                        "decision_id",
                    }
                ),
                commands=frozenset({"research.create_or_update"}),
            ),
            ResourcePolicy(
                kind="risks",
                path=command_center_path,
                format="json",
                id_field="risk_id",
                collection="risks",
                mutable_fields=frozenset(
                    {
                        "title",
                        "description",
                        "severity",
                        "likelihood",
                        "status",
                        "owner",
                        "due_date",
                        "mitigation",
                        "work_ids",
                        "decision_ids",
                    }
                ),
                commands=frozenset(
                    {"risk.create", "risk.update", "risk.archive"}
                ),
                archival="allowed",
            ),
            ResourcePolicy(
                kind="actions",
                path=command_center_path,
                format="json",
                id_field="action_id",
                collection="actions",
                mutable_fields=frozenset(
                    {
                        "title",
                        "description",
                        "status",
                        "owner",
                        "due_date",
                        "completed_at",
                        "work_ids",
                        "decision_ids",
                    }
                ),
                commands=frozenset(
                    {"action.create", "action.update", "action.complete"}
                ),
                archival="allowed",
            ),
            ResourcePolicy(
                kind="meeting-notes",
                path=command_center_path,
                format="json",
                id_field="note_id",
                collection="meeting_notes",
                mutable_fields=frozenset(
                    {"title", "body", "meeting_date", "author", "work_ids"}
                ),
                commands=frozenset({"document.patch_registered_fields"}),
                archival="allowed",
            ),
            ResourcePolicy(
                kind="fixtures",
                path="prototypes",
                format="json-directory",
                id_field="id",
                collection=None,
                mutable_fields=frozenset(
                    {
                        "purpose",
                        "description",
                        "initial_state",
                        "accepted_inputs",
                        "expected_events",
                        "expected_final_state",
                    }
                ),
                commands=frozenset({"fixture.create_or_update"}),
            ),
            ResourcePolicy(
                kind="master-plan",
                path="docs/production/game-development-master-plan.md",
                format="markdown",
                id_field="passage_id",
                collection=None,
                mutable_fields=frozenset(),
                commands=frozenset(),
                max_bytes=262_144,
            ),
            ResourcePolicy(
                kind="project-links",
                path="docs/production/project-link-register.csv",
                format="csv",
                id_field="link_id",
                collection=None,
                mutable_fields=frozenset(
                    {
                        "source_kind",
                        "source_id",
                        "target_kind",
                        "target_id",
                        "relation",
                    }
                ),
                commands=frozenset(),
            ),
        )
    )
