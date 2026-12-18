"""Kit-only helpers that run documented shell procedures on disposable copies."""
import os
import re
import shutil
import subprocess
from pathlib import Path


def kit_copy(root, dest):
    """Copy the tracked kit files: what a clone of the kit contains."""
    names = subprocess.check_output(["git", "ls-files"], cwd=root, encoding="utf-8").splitlines()
    for name in names:
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(root / name, target)
    return dest


def bash_blocks(markdown, heading):
    """The bash blocks of the section that starts with the line `heading...`."""
    blocks, block, inside, level = [], None, False, len(heading) - len(heading.lstrip("#"))
    for line in markdown.replace("\r\n", "\n").split("\n"):
        if block is not None:
            if line == "```":
                blocks.append("\n".join(block) + "\n")
                block = None
            else:
                block.append(line)
        elif line == "```bash" and inside:
            block = []
        elif line.startswith(heading):
            inside = True
        elif inside and re.match(rf"#{{1,{level}}} ", line):
            break
    return blocks


def find_bash():
    if os.name != "nt":
        return shutil.which("bash")
    # `bash` on the Windows PATH can be WSL: take the one that ships with Git.
    exec_path = Path(subprocess.check_output(["git", "--exec-path"], text=True).strip())
    for folder in exec_path.parents:
        if (folder / "bin/bash.exe").is_file():
            return str(folder / "bin/bash.exe")
    raise RuntimeError("Git Bash was not found")


def run_block(block, cwd, replace=()):
    """Run a documented block. Local paths replace the clones of public repositories."""
    script = "\n".join(line for line in block.splitlines() if not line.startswith("git clone "))
    for old, new in dict(replace).items():
        script = script.replace(old, new)
    run = subprocess.run([find_bash(), "-e", "-c", script], cwd=cwd,
                         capture_output=True, encoding="utf-8")
    if run.returncode or run.stderr:
        raise AssertionError(f"block failed ({run.returncode}):\n{run.stdout}{run.stderr}")
    return run.stdout


def broken_imports(project):
    """`@file` imports of CLAUDE.md that name no file."""
    text = (project / "CLAUDE.md").read_text(encoding="utf-8")
    return [name for name in re.findall(r"^@(\S+)\s*$", text, re.M) if not (project / name).is_file()]
