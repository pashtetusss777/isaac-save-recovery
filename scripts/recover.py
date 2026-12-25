"""Local JSON CLI for Isaac Save Recovery. Writes require a fresh preview token."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import uuid

from isaac import Save
import steam

BACKUPS = Path.home() / "IsaacSaveBackups"
PARTS = ("marks", "challenges", "secrets")
EDITIONS = {"rep": "Repentance", "plus": "Repentance+"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_files(paths, edition=None):
    saves = {}
    for label, path in paths.items():
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 65536:
            raise ValueError("Expected a regular save of at most 64 KiB")
        save = Save(path.read_bytes())
        if edition and save.plus != (edition == "Repentance+"):
            raise ValueError("Edition and save format disagree")
        saves[label] = save
    return saves


def scan(steam_dir, games, profiles):
    rows = []
    for number, (account, earned) in enumerate(profiles, 1):
        slots = []
        for edition, slot, storage, paths in steam.discover(steam_dir, games, account):
            row = dict(edition=edition, slot=slot, storage=storage)
            try:
                saves = read_files(paths, edition)
                row["files"] = {k: v.summary() for k, v in saves.items()}
            except (OSError, ValueError, struct.error) as exc:
                row["error"] = str(exc) if isinstance(exc, ValueError) else "Unreadable save"
            slots.append(row)
        rows.append(dict(profile=number, steam_count=len(earned), slots=slots))
    return rows


def select(args, steam_dir, games, account):
    if args.file:
        if args.slot or args.edition or not re.fullmatch(
            r"(?:rep[+_]|rgon_(?:steam_)?)?persistentgamedata[123]\.dat", args.file.name, re.I
        ):
            raise ValueError("Use --file alone with a standard slot filename")
        return {"manual": args.file.absolute()}, None, "manual"
    for edition, slot, storage, paths in steam.discover(steam_dir, games, account):
        if EDITIONS.get(args.edition) == edition and args.slot == slot:
            return paths, edition, storage
    raise ValueError("Select a detected --edition and --slot or provide --file")


def check_closed():
    if os.name != "nt":
        raise ValueError("Writing saves requires Windows")
    tasklist = Path(os.environ["SystemRoot"]) / "System32" / "tasklist.exe"
    tasks = subprocess.check_output([str(tasklist), "/FO", "CSV", "/NH"], timeout=15)
    if b'.exe"' not in tasks.lower():
        raise ValueError("Could not verify running processes")
    if re.search(rb'(?im)^"isaac(?:-ng)?\.exe"', tasks):
        raise ValueError("Close Isaac before restoring")


def replace(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def record(path, before, after):
    return dict(target=digest(os.fsencode(path.resolve())), before=digest(before),
                after=digest(after))


def load_backup(backup_id, paths, saves):
    if not re.fullmatch("[a-f0-9]{32}", backup_id):
        raise ValueError("Invalid backup ID")
    folder = BACKUPS / backup_id
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf8"))
    restored = read_files({k: folder / (k + ".dat") for k in paths})
    expected = {k: record(path, restored[k].data, saves[k].data) for k, path in paths.items()}
    if manifest != expected:
        raise ValueError("Wrong slot, damaged backup or newer progress; refusing rollback")
    return restored


def apply(paths, saves, outputs):
    check_closed()
    backup_id = uuid.uuid4().hex
    folder = BACKUPS / backup_id
    folder.mkdir(parents=True)
    manifest = {}
    for key, path in paths.items():
        data = saves[key].data
        copy = folder / (key + ".dat")
        copy.write_bytes(data)
        if copy.read_bytes() != data:
            raise ValueError("Backup verification failed")
        manifest[key] = record(path, data, outputs[key].data)
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf8")
    written = []
    try:
        for key, path in paths.items():
            if path.is_symlink() or path.read_bytes() != saves[key].data:
                raise ValueError("Save changed during backup")
            if outputs[key].data != saves[key].data:
                replace(path, outputs[key].data)
                written.append(key)
        actual = read_files(paths)
        if any(actual[k].data != outputs[k].data for k in paths):
            raise ValueError("Read-back verification failed")
    except BaseException:
        for key in reversed(written):
            if paths[key].read_bytes() == outputs[key].data:
                replace(paths[key], saves[key].data)
        print(f"Interrupted. Backup: {backup_id}", file=sys.stderr)
        raise
    return backup_id


def run(args):
    if args.steam and args.games:
        steam_dir, games = args.steam, args.games
    else:
        default_steam, default_games = steam.locations()
        steam_dir, games = args.steam or default_steam, args.games or default_games
    profiles = list(steam.profiles(steam_dir))
    if not profiles:
        raise ValueError("No local Steam achievement cache for Isaac")
    if args.action == "scan":
        return scan(steam_dir, games, profiles)
    if not args.profile or not 1 <= args.profile <= len(profiles):
        raise ValueError("Choose --profile from scan")
    account, earned = profiles[args.profile-1]
    paths, edition, storage = select(args, steam_dir, games, account)
    saves = read_files(paths, edition)
    report = dict(action=args.action, profile=args.profile, steam_count=len(earned),
                  edition=edition, slot=args.slot, storage=storage, files={})
    if args.action == "undo":
        if not args.backup or args.parts or args.hard_events:
            raise ValueError("Undo needs a backup ID and the same target")
        outputs = load_backup(args.backup, paths, saves)
        for k in paths:
            report["files"][k] = dict(before=saves[k].summary(), after=outputs[k].summary())
    else:
        if not args.parts or args.backup:
            raise ValueError("Choose --parts marks, challenges and/or secrets")
        if args.hard_events and (args.difficulty != "normal" or "marks" not in args.parts):
            raise ValueError("Mixed difficulty needs marks and a Normal baseline")
        outputs, eligible = {}, set()
        for k, save in saves.items():
            result, edits = save.plan(earned, args.parts, args.difficulty, args.hard_events)
            outputs[k] = result
            eligible.update(e["event"] for e in edits if e["kind"] == "mark" and not e["fixed"])
            report["files"][k] = dict(before=save.summary(), after=result.summary(), edits=edits)
        if set(args.hard_events) - eligible:
            raise ValueError("Select Hard only for suggested, variable-difficulty events")
    if all(saves[k].data == outputs[k].data for k in paths):
        report["status"] = "unchanged"
        return report
    state = {k: record(p, saves[k].data, outputs[k].data) for k, p in paths.items()}
    token = digest(json.dumps([account, sorted(earned), state, report], sort_keys=True).encode())
    if not args.confirm:
        report.update(status="preview", token=token)
    elif args.confirm != token:
        raise ValueError("Preview expired; review the new changes first")
    else:
        report.update(status="verified", backup=apply(paths, saves, outputs))
    return report


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["scan", "restore", "undo"])
    p.add_argument("--steam", type=Path, help="Steam installation folder")
    p.add_argument("--games", type=Path, help="Documents/My Games folder")
    p.add_argument("--profile", type=int)
    p.add_argument("--edition", choices=EDITIONS)
    p.add_argument("--slot", type=int, choices=(1, 2, 3))
    p.add_argument("--file", type=Path, help="Single manually selected slot file")
    p.add_argument("--parts", choices=PARTS, nargs="+")
    p.add_argument("--difficulty", choices=["normal", "hard"], default="normal")
    p.add_argument("--hard-events", nargs="+", type=int, default=[])
    p.add_argument("--backup", help="Backup ID for undo")
    p.add_argument("--confirm", help="Apply exactly the preview with this token")
    return p


if __name__ == "__main__":
    try:
        print(json.dumps(run(parser().parse_args())))
    except (OSError, ValueError, struct.error, KeyError, TypeError, AttributeError,
            subprocess.SubprocessError) as exc:
        message = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
        sys.exit("Recovery stopped: " + message)
