"""Tests of commit_hook.py: run it as the agent does, on throwaway repositories.

Run: python3 -I -m unittest discover -s tools -p "test_*.py"
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "commit_hook.py")


def repo(path, clean):
    """A git repository with a root map; unless clean, a changed source file its maps miss."""
    os.makedirs(path)
    subprocess.run(["git", "init", "-q", path], check=True)
    with open(os.path.join(path, "MAP.md"), "w") as f:
        f.write("# repo\n\nA test repository.\n")
    if not clean:
        os.makedirs(os.path.join(path, "sub"))
        with open(os.path.join(path, "sub", "job.py"), "w") as f:
            f.write("print('job')\n")
        with open(os.path.join(path, "sub", "other.py"), "w") as f:
            f.write("print('other')\n")


class CommitHook(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.TemporaryDirectory()
        self.addCleanup(self.home.cleanup)
        self.bad = os.path.join(self.home.name, "bad")
        self.good = os.path.join(self.home.name, "good")
        repo(self.bad, clean=False)
        repo(self.good, clean=True)

    def blocks(self, command, cwd):
        """True when the hook stops `command` run from `cwd`."""
        event = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": cwd}
        env = dict(os.environ, HOME=self.home.name)
        run = subprocess.run([sys.executable, "-I", HOOK], input=json.dumps(event),
                             capture_output=True, text=True, env=env)
        self.assertIn(run.returncode, (0, 2), run.stderr)
        return run.returncode == 2

    def test_a_commit_in_a_repository_with_a_map_finding_is_blocked(self):
        self.assertTrue(self.blocks("git commit -m x", self.bad))

    def test_a_commit_in_a_clean_repository_passes(self):
        self.assertFalse(self.blocks("git commit -m x", self.good))

    def test_a_command_that_is_not_a_commit_passes(self):
        self.assertFalse(self.blocks("git status", self.bad))

    def test_a_commit_after_cd_is_checked_in_the_folder_it_runs_in(self):
        self.assertFalse(self.blocks(f"cd {self.good} && git add -A && git commit -m x", self.bad))
        self.assertTrue(self.blocks(f"cd {self.bad} && git commit -m x", self.good))

    def test_git_dash_c_names_the_repository_checked(self):
        self.assertFalse(self.blocks(f"git -C {self.good} commit -m x", self.bad))
        self.assertTrue(self.blocks(f"git -C {self.bad} commit -m x", self.good))

    def test_relative_paths_home_and_quotes_are_followed(self):
        self.assertTrue(self.blocks("cd ../bad && git commit -m x", self.good))
        self.assertFalse(self.blocks("cd ~/good; git commit -m x", self.bad))
        self.assertFalse(self.blocks(f"git -C '{self.good}' commit -m 'a; cd {self.bad}'", self.bad))

    def test_every_commit_of_a_command_is_checked(self):
        command = f"git -C {self.good} commit -m x && git -C {self.bad} commit -m y"
        self.assertTrue(self.blocks(command, self.good))

    def test_a_command_it_cannot_split_is_checked_where_the_agent_runs(self):
        self.assertTrue(self.blocks(f"cd {self.good} && git commit -m 'unclosed", self.bad))

    def test_a_commit_it_cannot_place_is_checked_where_the_agent_runs(self):
        self.assertTrue(self.blocks("GIT_AUTHOR_NAME=x git commit -m x", self.bad))
        self.assertTrue(self.blocks(f"cd {self.home.name}/missing && git commit -m x", self.bad))

    def test_options_before_commit_are_passed_over(self):
        self.assertFalse(self.blocks(f"git -c user.name=x -C {self.good} commit -m x", self.bad))
        self.assertTrue(self.blocks("cd; cd bad && git commit -m x", self.good))


if __name__ == "__main__":
    unittest.main()
