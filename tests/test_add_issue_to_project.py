"""Shape tests for add-issue-to-project.yml.

Run: uv run --with pyyaml python -m unittest discover -s tests -v
"""

from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/add-issue-to-project.yml"


class ShapeTest(unittest.TestCase):
    def setUp(self):
        self.text = WORKFLOW.read_text()
        self.workflow = yaml.safe_load(self.text)
        self.job = self.workflow["jobs"]["add-to-project"]

    def test_runs_on_self_hosted_by_default(self):
        inputs = self.workflow[True]["workflow_call"]["inputs"]
        self.assertEqual(inputs["runner"]["default"], "pi-arm64")
        self.assertEqual(self.job["runs-on"], "${{ inputs.runner }}")

    def test_does_not_need_the_gh_cli(self):
        # The self-hosted runner image is not guaranteed to ship gh.
        run = self.job["steps"][0]["run"]
        self.assertNotIn("gh api", run)
        self.assertIn("https://api.github.com/graphql", run)

    def test_inputs_reach_shell_only_through_env(self):
        run = self.job["steps"][0]["run"]
        self.assertNotIn("${{", run)
        env = self.job["steps"][0]["env"]
        self.assertEqual(env["GH_TOKEN"], "${{ secrets.PROJECT_PAT }}")

    def test_fails_on_graphql_errors(self):
        # GraphQL answers 200 with an "errors" array; curl -f alone would pass it.
        self.assertIn('"errors"', self.job["steps"][0]["run"])


if __name__ == "__main__":
    unittest.main()
