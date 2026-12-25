"""Read supported Isaac saves and calculate changes in memory."""
import struct

from rewards import CHALLENGES, EVENTS, TITLES


def _crc_entry(value):
    # Isaac builds its CRC table using arithmetic right shifts on signed int32.
    for _ in range(8):
        value = (value >> 1) ^ (-306674912 if value & 1 else 0)
    return value & 0xffffffff


TABLE = tuple(map(_crc_entry, range(256)))


def checksum(data):
    crc = 0x01234589
    for byte in data[16:-4]:
        crc = (crc >> 8) ^ TABLE[(crc ^ byte) & 255]
    return struct.pack("<I", crc ^ 0xffffffff)


class Save:
    def __init__(self, data):
        data = bytes(data)
        if len(data) < 3900 or data[-4:] != checksum(data):
            raise ValueError("Missing data or invalid save checksum")
        self.data = data
        self.count = struct.unpack_from("<I", data, 28)[0]
        counters = struct.unpack_from("<I", data, 40+self.count)[0] if self.count <= 642 else 0
        if (data[:16], self.count, counters) not in {
            (b"ISAACNGSAVE09R  ", 638, 496),
            (b"ISAACNGSAVE09R  ", 641, 521),
            (b"ISAACNGSAVE09R  ", 641, 523),
            (b"ISAACNGSAVE09R  ", 642, 523),
            (b"ISAACNGSAVE10R  ", 642, 523),
        }:
            raise ValueError("Unsupported save version")
        self.plus = self.count != 638
        pos = 20
        for index, (count, width) in enumerate((
            (self.count, 1), (counters, 4), (14, 4), (733, 1),
            (7, 1), (104, 1), (46, 1), (27, 4), (2, 4),
        ), 1):
            size = count if index == 1 else count*4
            if struct.unpack_from("<III", data, pos) != (index, size, count):
                raise ValueError(f"Unsupported chunk {index}")
            pos += 12
            if index == 2:
                self.events = pos
            if index == 7:
                self.challenges = pos
            pos += count*width
        tag, size, seeds = struct.unpack_from("<III", data, pos)
        if tag != 10 or seeds not in (80, 82) or size != 4*seeds:
            raise ValueError("Unsupported seed chunk")
        pos += 12 + seeds
        if len(data) < pos+52:
            raise ValueError("Missing bestiary")
        tag, size, sections = struct.unpack_from("<III", data, pos)
        if tag != 11 or sections != 4:
            raise ValueError("Unsupported bestiary")
        pos += 12
        # Each bestiary entry stores a key and a value; size counts only keys.
        for expected in (4, 2, 3, 1):
            kind, length = struct.unpack_from("<II", data, pos)
            if kind != expected or length % 4 or length > size:
                raise ValueError("Invalid bestiary section")
            size -= length
            pos += 8 + 2*length
        if data.startswith(b"ISAACNGSAVE10R"):
            if struct.unpack_from("<III", data, pos) != (12, 37, 37):
                raise ValueError("Unsupported final chunk")
            pos += 49
        if size or pos+8 != len(data):
            raise ValueError("Unexpected save length")
        secrets = data[32:32+self.count]
        challenges = data[self.challenges:self.challenges+46]
        if max(secrets + challenges) > 1 or secrets[0] or challenges[0]:
            raise ValueError("Invalid unlock flags")
        self.secrets = {i for i, flag in enumerate(secrets) if flag}
        self.cleared = {i for i, flag in enumerate(challenges) if flag}
        self.marks = {i: struct.unpack_from("<I", data, self.events+4*i)[0]
                      for i, *_ in EVENTS}
        valid = {0, 1, 3, 5, 7, 15} if self.plus else {0, 1, 2}
        if set(self.marks.values()) - valid:
            raise ValueError("Unknown completion mark encoding")

    def summary(self):
        return dict(secrets=len(self.secrets), challenges=len(self.cleared),
                    marks=sum(bool(v) for v in self.marks.values()))

    def plan(self, steam, parts, difficulty, hard_events=()):
        out = bytearray(self.data)
        edits = []
        if "marks" in parts:
            for event, name, boss, reward, greedier in EVENTS:
                if greedier and greedier in steam:
                    reward = greedier
                if not reward or reward not in steam:
                    continue
                fixed = boss in ("Heart", "Greed")
                hard = (reward == greedier or boss == "Heart") if fixed else (
                    difficulty == "hard" or event in hard_events)
                old = self.marks[event]
                # Account-wide achievements cannot prove an upgrade of an existing
                # Normal clear. Only Heart and Greedier have difficulty evidence.
                if old and (not fixed or not hard):
                    continue
                if self.plus:
                    new = old | (3 if hard else 1)
                else:
                    new = max(old, 2 if hard else 1)
                if new == old:
                    continue
                struct.pack_into("<I", out, self.events+4*event, new)
                mode = ("Greedier" if hard else "Greed") if greedier else (
                    "Hard" if hard else "Normal")
                edits.append(dict(kind="mark", event=event, character=name, boss=boss,
                                  mode=mode, fixed=fixed, reward=reward))
        if "challenges" in parts:
            for i, reward in enumerate(CHALLENGES, 1):
                if reward in steam and i not in self.cleared:
                    out[self.challenges+i] = 1
                    edits.append(dict(kind="challenge", number=i, title=TITLES[i-1], reward=reward))
        if "secrets" in parts:
            for reward in sorted(steam - self.secrets):
                if 0 < reward < self.count:
                    out[32+reward] = 1
                    edits.append(dict(kind="secret", reward=reward))
        out[-4:] = checksum(out)
        result = Save(bytes(out))
        return result, edits
