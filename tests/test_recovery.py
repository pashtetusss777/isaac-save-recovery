"""Synthetic files only. No installed game or Steam account required."""
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import recover
from isaac import Save, checksum
from rewards import CHALLENGES, EVENTS, TITLES


def fake_save(n=642):
    header = b"ISAACNGSAVE10R  " if n == 642 else b"ISAACNGSAVE09R  "
    data = bytearray(header + bytes(4))
    counts = (n, 496 if n == 638 else 523, 14, 733, 7, 104, 46, 27, 2, 80)
    for tag, count in enumerate(counts, 1):
        size = count if tag == 1 else 4*count
        width = 4 if tag in (2, 3, 8, 9) else 1
        data.extend(struct.pack("<III", tag, size, count) + bytes(count*width))
    data.extend(struct.pack("<III", 11, 0, 4))
    for section in (4, 2, 3, 1):
        data.extend(struct.pack("<II", section, 0))
    if n == 642:
        data.extend(struct.pack("<III", 12, 37, 37) + bytes(37))
    data.extend(bytes(8))
    data[-4:] = checksum(data)
    return bytes(data)


def kv(values):
    data = bytearray()
    for key, value in values.items():
        if isinstance(value, dict):
            tag, payload = 0, kv(value)
        elif isinstance(value, str):
            tag, payload = 1, value.encode() + b"\0"
        else:
            tag, payload = 2, struct.pack("<I", value)
        data.extend(bytes([tag]) + key.encode() + b"\0" + payload)
    return bytes(data) + b"\x08"


class Marks(unittest.TestCase):
    def test_indices(self):
        self.assertEqual(len({r[0] for r in EVENTS}), 408)
        self.assertEqual(len({r[1] for r in EVENTS}), 34)
        self.assertNotIn(212, {r[0] for r in EVENTS})
        self.assertEqual(len(set(CHALLENGES)), 45)
        self.assertEqual(len(TITLES), 45)

    def test_versions_and_evidence(self):
        for n, hard in ((638, 2), (641, 3), (642, 3)):
            base = Save(fake_save(n))
            after, edits = base.plan({77, 205, 194, 288, 618}, ["marks"], "hard")
            self.assertEqual({e["event"] for e in edits}, {116, 132, 178, 273, 368})
            self.assertEqual(after.marks[116], hard)
            self.assertEqual(after.marks[132], 1)
            self.assertFalse(after.secrets)
            self.assertEqual(after.marks[86], 0)
            self.assertEqual(after.marks[179], 0)
            again, edits = after.plan({77, 205, 194, 288, 618}, ["marks"], "hard")
            self.assertEqual((again.data, edits), (after.data, []))

    def test_mixed_and_online_flags(self):
        data = bytearray(fake_save())
        offset = Save(data).events
        struct.pack_into("<I", data, offset + 4*132, 5)
        data[-4:] = checksum(data)
        after, _ = Save(data).plan({170, 205, 207, 298}, ["marks"], "normal", [118])
        self.assertEqual([after.marks[i] for i in (30, 116, 118, 132)], [3, 1, 3, 7])

    def test_secret_limit_and_challenges(self):
        save = Save(fake_save(638))
        out, _ = save.plan({97,99,101,95,224,331,641}, ["challenges","secrets"], "normal")
        self.assertEqual(out.cleared, {9,11,15,20,21,31})
        self.assertEqual(len(out.secrets), 6)
        self.assertEqual(save.marks, out.marks)

    def test_corrupt_or_unknown(self):
        data = bytearray(fake_save())
        data[180] ^= 1
        with self.assertRaises(ValueError):
            Save(data)
        data[11:13] = b"99"
        with self.assertRaises(ValueError):
            Save(data)


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for mock in (patch.object(recover, "BACKUPS", self.root / "backups"),
                     patch.object(recover, "check_closed")):
            mock.start()
            self.addCleanup(mock.stop)
        cache = self.root / "appcache/stats"
        cache.mkdir(parents=True)
        groups, stats = {}, {}
        for i in range(1, 642):
            group, bit = divmod(i-1, 32)
            key = str(group+1)
            spec = groups.setdefault(key, {"type": "ACHIEVEMENTS", "bits": {}})
            spec["bits"][str(bit)] = {"name": str(i)}
            if i in (97, 205, 207):
                stats.setdefault(key, {"data": 0})["data"] |= 1 << bit
        (cache / "UserGameStatsSchema_250900.bin").write_bytes(kv({"250900":{"stats":groups}}))
        (cache / "UserGameStats_42_250900.bin").write_bytes(kv({"cache":stats}))
        self.folder = self.root / "Binding of Isaac Repentance+"
        (self.folder / "Repentogon").mkdir(parents=True)
        (self.folder / "options.ini").write_text("SteamCloud=0\n")
        self.slot = self.folder / "persistentgamedata2.dat"
        self.rgon = self.folder / "Repentogon/rgon_persistentgamedata2.dat"
        self.slot.write_bytes(fake_save())
        self.rgon.write_bytes(fake_save(641))

    def call(self, action="restore", *extra):
        args = [action, "--steam", str(self.root), "--games", str(self.root)]
        if action != "scan":
            args.extend("--profile 1 --edition plus --slot 2".split())
        if action == "restore":
            args.extend("--parts marks challenges --difficulty hard".split())
        return recover.run(recover.parser().parse_args(args + list(extra)))

    def test_preview_apply_and_undo(self):
        self.assertEqual(self.call("scan")[0]["steam_count"], 3)
        token = self.call()["token"]
        self.assertFalse(recover.BACKUPS.exists())
        result = self.call("restore", "--confirm", token)
        self.assertEqual(self.call()["status"], "unchanged")
        for path, n in ((self.slot, 642), (self.rgon, 641)):
            data = path.read_bytes()
            changes = {i for i, (a,b) in enumerate(zip(data[:-4], fake_save(n))) if a != b}
            self.assertEqual(changes, {44+n+4*116, 44+n+4*118, 3096+n+9})
            self.assertEqual(Save(data).cleared, {9})
        undo = ("undo", "--backup", result["backup"])
        self.call(*undo, "--confirm", self.call(*undo)["token"])
        self.assertEqual(self.slot.read_bytes(), fake_save())
        self.assertEqual(self.rgon.read_bytes(), fake_save(641))

    def test_game_open_and_stale_preview(self):
        token = self.call()["token"]
        recover.check_closed.side_effect = ValueError("game open")
        with self.assertRaisesRegex(ValueError, "game open"):
            self.call("restore", "--confirm", token)
        self.slot.write_bytes(Save(fake_save()).plan({45}, ["secrets"], "normal")[0].data)
        with self.assertRaisesRegex(ValueError, "expired"):
            self.call("restore", "--confirm", token)
        self.assertFalse(recover.BACKUPS.exists())

    def test_partial_write_reverts_first_file(self):
        token = self.call()["token"]
        replace = recover.replace

        def fail_on_second(path, data):
            if path == self.rgon:
                raise OSError("busy")
            replace(path, data)

        with patch.object(recover, "replace", fail_on_second), patch("sys.stderr"):
            with self.assertRaises(OSError):
                self.call("restore", "--confirm", token)
        self.assertEqual(self.slot.read_bytes(), fake_save())

    def test_newer_progress_blocks_undo(self):
        result = self.call("restore", "--confirm", self.call()["token"])
        save = Save(self.slot.read_bytes())
        self.slot.write_bytes(save.plan({45}, ["secrets"], "normal")[0].data)
        with self.assertRaisesRegex(ValueError, "newer progress"):
            self.call("undo", "--backup", result["backup"])

    def test_cloud_path(self):
        (self.folder / "options.ini").write_text("SteamCloud=1\n")
        remote = self.root / "userdata/42/250900/remote"
        remote.mkdir(parents=True)
        (remote / "rep+persistentgamedata2.dat").write_bytes(fake_save())
        result = self.call()
        self.assertEqual(result["storage"], "cloud")
        self.assertEqual(set(result["files"]), {"vanilla"})
