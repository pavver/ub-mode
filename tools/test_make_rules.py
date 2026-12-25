"""Tests of make_rules.py: run it as a maintainer does, on throwaway repositories.

Run: python3 -I -m unittest discover -s tools -p "test_*.py"
"""
import os
import subprocess
import sys
import tempfile
import unittest

TOOLS = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(TOOLS, "make_rules.py")
HEADING = "# Working principles (ub-mode)"
RULES = "# For agents\n\nProject rules: never touch the device in the field.\n"


def read(path):
    with open(path) as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


class MakeRules(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = os.path.join(self.tmp.name, "repo")
        os.makedirs(self.repo)
        self.rules = os.path.join(self.tmp.name, "rules.md")
        write(self.rules, RULES)

    def run_script(self, *args):
        return subprocess.run([sys.executable, "-I", SCRIPT, self.repo, *args],
                              capture_output=True, text=True)

    def agents(self):
        return read(os.path.join(self.repo, "AGENTS.md"))

    def test_project_rules_come_first_then_the_principles(self):
        run = self.run_script(self.rules)
        self.assertEqual(run.returncode, 0, run.stderr)
        text = self.agents()
        self.assertTrue(text.startswith(RULES))
        self.assertIn("\n" + HEADING + "\n", text)
        self.assertIn("\n## Always\n", text)
        self.assertIn("* The project rules above win over these principles.", text)
        self.assertIn("`tools/ub-mode/check_maps.py", text)
        self.assertNotIn("<skill>", text)
        self.assertNotIn("this skill", text)
        self.assertNotIn("\n# Always", text)

    def test_claude_md_points_to_agents_md_and_the_tools_are_copied(self):
        self.run_script(self.rules)
        self.assertEqual(read(os.path.join(self.repo, "CLAUDE.md")), "@AGENTS.md\n")
        for name in ["check_maps.py", "loc.py"]:
            self.assertEqual(read(os.path.join(self.repo, "tools", "ub-mode", name)),
                             read(os.path.join(TOOLS, name)))
        self.assertEqual(read(os.path.join(self.repo, "tools", "ub-mode", "LICENSE")),
                         read(os.path.join(TOOLS, os.pardir, "LICENSE")))

    def test_without_a_rules_file_the_project_rules_of_agents_md_are_kept(self):
        self.run_script(self.rules)
        first = self.agents()
        write(os.path.join(self.repo, "AGENTS.md"), first.replace("## Always", "## Stale"))
        run = self.run_script()
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(self.agents(), first)

    def test_an_agents_md_without_principles_is_taken_whole_as_project_rules(self):
        write(os.path.join(self.repo, "AGENTS.md"), RULES)
        run = self.run_script()
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertTrue(self.agents().startswith(RULES + "\n" + HEADING))

    def test_no_rules_file_and_no_agents_md_is_an_error(self):
        run = self.run_script()
        self.assertEqual(run.returncode, 1)
        self.assertIn("AGENTS.md", run.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "AGENTS.md")))

    def test_a_claude_md_with_other_content_is_left_alone_and_reported(self):
        write(os.path.join(self.repo, "CLAUDE.md"), "My own notes.\n")
        run = self.run_script(self.rules)
        self.assertEqual(run.returncode, 1)
        self.assertIn("CLAUDE.md", run.stderr)
        self.assertEqual(read(os.path.join(self.repo, "CLAUDE.md")), "My own notes.\n")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "AGENTS.md")))


if __name__ == "__main__":
    unittest.main()
