from __future__ import annotations

import unittest

from tools.project_audit.authority import (
    AuthorityError,
    AuthorityRegistry,
    ResourcePolicy,
    default_authority_registry,
)


class AuthorityRegistryTests(unittest.TestCase):
    def test_registry_exposes_only_named_capabilities(self) -> None:
        registry = default_authority_registry()

        self.assertEqual(
            registry.policy("decisions").commands,
            frozenset({"decision.append"}),
        )
        self.assertIn("decision", registry.policy("decisions").mutable_fields)
        self.assertIn(
            "changes_decision_id", registry.policy("decisions").mutable_fields
        )
        self.assertIn("work.transition", registry.policy("work").commands)
        with self.assertRaisesRegex(AuthorityError, "RESOURCE_KIND_NOT_REGISTERED"):
            registry.policy("arbitrary-files")

    def test_registry_rejects_duplicate_resource_kinds(self) -> None:
        policy = ResourcePolicy(
            kind="work",
            path="docs/production/dependency-register.csv",
            format="csv",
            id_field="work_id",
            collection=None,
            mutable_fields=frozenset({"status"}),
            commands=frozenset({"work.transition"}),
        )

        with self.assertRaisesRegex(AuthorityError, "RESOURCE_KIND_DUPLICATED"):
            AuthorityRegistry((policy, policy))

    def test_default_registry_declares_explicit_fields_for_each_managed_kind(self) -> None:
        registry = default_authority_registry()
        expected = {
            "work",
            "decisions",
            "scope",
            "research",
            "risks",
            "actions",
            "meeting-notes",
            "fixtures",
        }

        for kind in expected:
            policy = registry.policy(kind)
            self.assertEqual(policy.kind, kind)
            self.assertTrue(policy.path)
            self.assertTrue(policy.id_field)
            self.assertIsInstance(policy.mutable_fields, frozenset)
            self.assertIsInstance(policy.commands, frozenset)

        self.assertEqual(
            registry.policy("risks").commands,
            frozenset({"risk.create", "risk.update", "risk.archive"}),
        )
        self.assertEqual(
            registry.policy("actions").commands,
            frozenset({"action.create", "action.update", "action.complete"}),
        )
        self.assertEqual(registry.policy("risks").collection, "risks")
        self.assertEqual(registry.policy("meeting-notes").collection, "meeting_notes")


if __name__ == "__main__":
    unittest.main()
