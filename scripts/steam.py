"""Read only the local Steam cache for app 250900."""
from pathlib import Path
import os
import re
import struct


def keyvalues(data):
    """Binary KeyValues subset used by the Steam stats cache."""
    pos = 0

    def string():
        nonlocal pos
        end = data.index(b"\0", pos)
        value = data[pos:end].decode("utf-8", errors="replace")
        pos = end + 1
        return value

    def section(depth):
        nonlocal pos
        if depth > 20:
            raise ValueError("Unexpected cache depth")
        obj = {}
        while pos < len(data):
            tag = data[pos]
            pos += 1
            if tag == 8:
                return obj
            key = string()
            if tag == 0:
                obj[key] = section(depth+1)
            elif tag == 1:
                obj[key] = string()
            elif tag in (2, 3):
                obj[key] = struct.unpack_from("<I", data, pos)[0]
                pos += 4
            else:
                raise ValueError("Unsupported Steam cache type")
        raise ValueError("Truncated Steam cache")

    return section(0)


def achievements(schema, stats):
    groups = keyvalues(schema)["250900"]["stats"]
    cache = keyvalues(stats)["cache"]
    seen, earned = set(), set()
    for group, spec in groups.items():
        if spec.get("type") != "ACHIEVEMENTS":
            continue
        mask = cache.get(group, {}).get("data", 0)
        for bit, info in spec["bits"].items():
            achievement = int(info["name"])
            if not 0 <= int(bit) < 32 or achievement in seen:
                raise ValueError("Invalid Steam achievement map")
            seen.add(achievement)
            if mask & (1 << int(bit)):
                earned.add(achievement)
    if seen not in (set(range(1,638)), set(range(1,641)), set(range(1,642))):
        raise ValueError("Unsupported or incomplete Steam achievement schema")
    return earned


def locations():
    """Resolve the Windows Documents known folder, including OneDrive redirection."""
    if os.name != "nt":
        raise ValueError("Specify --steam and --games outside Windows")
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
        steam = Path(winreg.QueryValueEx(key, "SteamPath")[0])
    shell = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, shell) as key:
        docs = Path(os.path.expandvars(winreg.QueryValueEx(key, "Personal")[0]))
    return steam, docs / "My Games"


def profiles(steam):
    folder = steam / "appcache" / "stats"
    schema = (folder / "UserGameStatsSchema_250900.bin").read_bytes()
    for path in sorted(folder.glob("UserGameStats_*_250900.bin")):
        account = path.stem.split("_")[1]
        if account.isdecimal():
            yield account, achievements(schema, path.read_bytes())


def discover(steam, games, account):
    remote = steam / "userdata" / account / "250900" / "remote"
    for edition, prefix in (("Repentance", "rep_"), ("Repentance+", "rep+")):
        folder = games / ("Binding of Isaac " + edition)
        options = folder / "options.ini"
        if not options.is_file():
            continue
        match = re.search(r"(?im)^SteamCloud\s*=\s*([01])\s*$",
                          options.read_text(encoding="utf-8-sig", errors="replace"))
        if not match:
            continue
        cloud = match[1] == "1"
        for slot in (1, 2, 3):
            name = f"persistentgamedata{slot}.dat"
            candidates = {"vanilla": remote / (prefix+name) if cloud else folder / name}
            if prefix == "rep+":
                candidates["rgon"] = (remote / ("rgon_steam_"+name) if cloud
                                      else folder / "Repentogon" / ("rgon_"+name))
            paths = {k: v for k, v in candidates.items() if v.is_file()}
            if paths:
                yield edition, slot, "cloud" if cloud else "local", paths
