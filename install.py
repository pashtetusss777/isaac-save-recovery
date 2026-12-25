"""Install the local skill bundle for one or more Agent Skills clients."""
import argparse
from hashlib import sha256
from pathlib import Path
import shutil
import sys
import tempfile

NAME = "isaac-save-recovery"
SOURCE = Path(__file__).resolve().parent
SHARED = ".agents/skills"
TARGETS = {
    **dict.fromkeys(("shared", "codex", "opencode", "cursor", "copilot", "gemini"), SHARED),
    "claude": ".claude/skills",
    "antigravity": ".gemini/config/skills",
}
FILES = ("SKILL.md", "agents/openai.yaml", "scripts/recover.py", "scripts/isaac.py",
         "scripts/steam.py", "scripts/rewards.py")
STAMP = ".isaac-save-recovery.sha256"


def fingerprint(folder):
    checksum = sha256()
    for name in FILES:
        data = (folder / name).read_bytes()
        checksum.update(name.encode() + b"\0" + sha256(data).digest())
    return checksum.hexdigest()


def install(destination):
    if destination.resolve() == SOURCE:
        return "Already installed (source)"
    exists = destination.exists()
    if exists:
        # Never replace a checkout, an unmanaged installation or user edits.
        expected = {*FILES, STAMP, "scripts", "agents"}
        found = {p.relative_to(destination).as_posix() for p in destination.rglob("*")}
        if (destination.is_symlink() or destination.resolve() != destination.parent.resolve() / NAME
                or found != expected
                or any((destination / name).resolve() != destination.resolve() / name for name in found)
                or (destination / STAMP).read_text() != fingerprint(destination)):
            raise ValueError(f"Existing or modified files in {destination}; left untouched")
        if fingerprint(destination) == fingerprint(SOURCE):
            return "Up to date"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        staged, old = Path(temp) / "new", Path(temp) / "old"
        for name in FILES:
            out = staged / name
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE / name, out)
        (staged / STAMP).write_text(fingerprint(staged))
        if exists:
            destination.rename(old)
        try:
            staged.rename(destination)
        except OSError:
            if exists:
                old.rename(destination)
            raise
    return "Updated" if exists else "Installed"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agents", choices=[*TARGETS, "all"], nargs="+")
    agents = parser.parse_args().agents
    targets = TARGETS if "all" in agents else agents
    for root in dict.fromkeys(TARGETS[name] for name in targets):
        destination = Path.home() / root / NAME
        print(f"{install(destination)}: {destination}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
