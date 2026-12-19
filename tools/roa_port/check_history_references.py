"""Check literal history assignments against effective CK3 and ROA definitions.

Run with python -B tools/roa_port/check_history_references.py.
Use --rice to load the Workshop files before ROA (same-path overrides).
Use --dynasties to include unresolved family IDs. This complements the capital
checks in check_rite.py and check_culture.py. It does not simulate game events.
"""
import re
import sys
from collections import Counter
from pathlib import Path

from pdxblocks import blocks, read

ROOT = Path(__file__).resolve().parents[2]
VANILLA = Path("C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game")
RICE = Path("C:/Program Files (x86)/Steam/steamapps/workshop/content/1158310/2273832430")
BASES = (VANILLA, RICE, ROOT) if "--rice" in sys.argv else (VANILLA, ROOT)
FIELDS = {
    "rite": "common/religion/rite_types",
    "culture": "common/culture/cultures",
    "faith": "common/religion/faith_types",
    "dynasty": "common/dynasties",
}
ASSIGNMENT = re.compile(
    r'(?m)^[ \t]*(rite|culture|faith|dynasty)[ \t]*=[ \t]*"?([\w.-]+)"?(?=[ \t\r\n}#]|$)'
)


def effective(folder):
    return {
        p.relative_to(base): p
        for base in BASES
        for p in (base / folder).rglob("*.txt")
    }


def main():
    if not (VANILLA / "history/characters").is_dir():
        raise SystemExit("Vanilla character history not found")
    if RICE in BASES and not (RICE / "descriptor.mod").is_file():
        raise SystemExit("RICE Workshop files not found")
    known = {
        field: {key for p in effective(folder).values() for key, _, _ in blocks(read(p))}
        for field, folder in FIELDS.items()
        if field != "dynasty" or "--dynasties" in sys.argv
    }
    checked = Counter()
    errors = Counter()
    for folder in ("history/characters", "history/provinces"):
        for path in effective(folder).values():
            text = read(path)
            for match in ASSIGNMENT.finditer(text):
                field, value = match.groups()
                if field not in known:
                    continue
                checked[field] += 1
                if value not in known[field]:
                    line = text.count("\n", 0, match.start()) + 1
                    print(f"{path}:{line} unknown {field} {value}")
                    errors[field, value] += 1
    print(f"Checked {dict(checked)}. Unknown keys {len(errors)}, uses {sum(errors.values())}.")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
