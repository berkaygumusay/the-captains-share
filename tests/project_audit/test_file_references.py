from __future__ import annotations

import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MODULE = (ROOT / "tools/project_audit/static/file-references.js").as_uri()


class FileReferenceModuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.node = os.environ.get("PROJECT_AUDIT_NODE") or shutil.which("node")
        if not cls.node:
            raise unittest.SkipTest("working Node.js is unavailable")
        probe = subprocess.run([cls.node, "--version"], capture_output=True, text=True)
        if probe.returncode != 0:
            raise unittest.SkipTest("working Node.js is unavailable")

    def tokenize(self, text: str) -> list[dict[str, object]]:
        script = f'''import {{ createFileReferenceIndex, tokenizeFileReferences }} from {json.dumps(MODULE)};
const index = createFileReferenceIndex([
  {{path: "README.md"}},
  {{path: ".gitignore"}},
  {{path: "docs/design/game-flow-spec.md"}},
  {{path: "docs/archive/shared.md"}},
  {{path: "notes/shared.md"}}
]);
console.log(JSON.stringify(tokenizeFileReferences({json.dumps(text)}, index)));
'''
        completed = subprocess.run(
            [self.node, "--input-type=module", "--eval", script],
            check=True,
            capture_output=True,
            text=True,
        )
        return json.loads(completed.stdout)

    def test_exact_path_and_line_preserve_punctuation(self) -> None:
        tokens = self.tokenize("See (docs/design/game-flow-spec.md:646), now.")
        reference = next(token for token in tokens if token["kind"] == "reference")
        self.assertEqual(
            reference,
            {
                "kind": "reference",
                "text": "docs/design/game-flow-spec.md:646",
                "candidate": "docs/design/game-flow-spec.md",
                "paths": ["docs/design/game-flow-spec.md"],
                "line": 646,
            },
        )
        self.assertEqual(
            "".join(token["text"] for token in tokens),
            "See (docs/design/game-flow-spec.md:646), now.",
        )

    def test_unique_and_ambiguous_basenames(self) -> None:
        unique = next(
            token for token in self.tokenize("README.md") if token["kind"] == "reference"
        )
        ambiguous = next(
            token for token in self.tokenize("shared.md") if token["kind"] == "reference"
        )
        self.assertEqual(unique["paths"], ["README.md"])
        self.assertEqual(
            ambiguous["paths"], ["docs/archive/shared.md", "notes/shared.md"]
        )

    def test_extensionless_known_file_and_false_positive(self) -> None:
        tokens = self.tokenize("Open .gitignore but not missing.md or docs/.")
        references = [token for token in tokens if token["kind"] == "reference"]
        self.assertEqual(
            [token["candidate"] for token in references], [".gitignore"]
        )
