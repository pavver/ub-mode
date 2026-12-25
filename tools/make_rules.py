"""Write ub-mode into a repository: AGENTS.md (project rules, then these principles),
CLAUDE.md pointing to it, and tools/ub-mode/ (check_maps.py, loc.py, LICENSE).

Usage: python3 -I make_rules.py REPO [PROJECT_RULES.md]

Without PROJECT_RULES.md the project rules are the part of REPO/AGENTS.md above the
principles, so running it again refreshes the principles and keeps the project rules.
"""
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
UB = os.path.dirname(HERE)
HEADING = "# Working principles (ub-mode)"
CLAUDE = "@AGENTS.md\n"
TOOLS = [("tools/check_maps.py", "check_maps.py"), ("tools/loc.py", "loc.py"), ("LICENSE", "LICENSE")]
INTRO = (
    "From [ub-mode](https://github.com/pavver/ub-mode) (MIT, © Robert C. Martin; see `tools/ub-mode/LICENSE`). "
    "Every change goes through these phases in order: Size, Find, Design, Build, Check, Finish. "
    "Done Means at the end says when it is done.\n\n"
    "The scripts named here live in `tools/ub-mode/`: `tools/ub-mode/check_maps.py` and `tools/ub-mode/loc.py`.\n\n"
)


def principles(skill):
    """The rules of SKILL.md from `# Always` on, worded for a repository and one level down."""
    body = "# Always" + skill.split("# Always", 1)[1]
    body = body.replace("<skill>/tools/", "tools/ub-mode/")
    body = body.replace("* Project rules (CLAUDE.md, AGENTS.md) win over this skill.",
                        "* The project rules above win over these principles.")
    body = body.replace("this skill", "these principles")
    return re.sub(r"^(#+) ", lambda m: "#" + m.group(1) + " ", body, flags=re.M)


def project_rules(agents):
    """The project part of an AGENTS.md: everything above the principles."""
    return agents.split("\n" + HEADING + "\n", 1)[0].rstrip() + "\n"


def agents_md(project, skill):
    return project.rstrip() + "\n\n" + HEADING + "\n\n" + INTRO + principles(skill).lstrip()


def read(path):
    with open(path) as f:
        return f.read()


def fail(message):
    print(message, file=sys.stderr)
    sys.exit(1)


def main(argv):
    if len(argv) not in (2, 3):
        fail(__doc__.strip())
    repo = argv[1]
    agents_path = os.path.join(repo, "AGENTS.md")
    claude_path = os.path.join(repo, "CLAUDE.md")
    if len(argv) == 3:
        project = read(argv[2])
    elif os.path.exists(agents_path):
        project = project_rules(read(agents_path))
    else:
        fail(f"{agents_path} does not exist: name a project rules file")
    if os.path.exists(claude_path) and read(claude_path) != CLAUDE:
        fail(f"{claude_path} holds something else; move it into the project rules first")
    text = agents_md(project, read(os.path.join(UB, "SKILL.md")))
    with open(agents_path, "w") as f:
        f.write(text)
    with open(claude_path, "w") as f:
        f.write(CLAUDE)
    target = os.path.join(repo, "tools", "ub-mode")
    os.makedirs(target, exist_ok=True)
    for source, name in TOOLS:
        shutil.copy(os.path.join(UB, source), os.path.join(target, name))
    print(f"written {agents_path}: {len(text.splitlines())} lines")


if __name__ == "__main__":
    main(sys.argv)
