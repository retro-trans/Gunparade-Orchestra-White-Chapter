"""Compare numeric tokens in the extracted script and stripped English exports."""
import argparse
import hashlib
from pathlib import Path
from collections import Counter
import json
import re
import unicodedata

from build import SRC, TR, WORK, load


SLOT = re.compile(r"%[0-9]{3}[A-Z]")


def numbers(value):
    normalized = unicodedata.normalize("NFKC", value)
    normalized = SLOT.sub(" ", normalized)
    normalized = re.sub(r"(?<!\d)\d{1,3}(?:,\d{3})+(?!\d)",
                        lambda m: m[0].replace(",", ""), normalized)
    normalized = re.sub(r"(?<![\d.])(\d+)万(?=円|人|キロ|km|もの)",
                        lambda m: str(int(m[1]) * 10000), normalized)
    return sorted(re.findall(r"\d+(?:\.\d+)?", normalized))


REVIEW = Path(__file__).resolve().parents[1] / "docs" / "number-review.json"


def signature(rows, english, index):
    context = [(r["id"], r["jp"], english.get(r["id"]))
               for r in rows[max(0, index-4):index+5]]
    return hashlib.sha256(json.dumps(context).encode()).hexdigest()


def scan(pending=False):
    reviewed = load(REVIEW) if pending else {}
    english = {}
    for folder in (TR, TR / "scripts"):
        for path in sorted(folder.glob("*.en.json")):
            english.update(load(path))
    rows = load(SRC / "rows.json")
    for index, row in enumerate(rows):
        key = row["id"]
        if key not in english:
            continue
        source, target = row["jp"], english[key]
        slots = sorted(SLOT.findall(source)), sorted(SLOT.findall(target))
        if slots[0] != slots[1]:
            yield dict(id=key, kind="slot", source=slots[0], english=slots[1])
        left, right = numbers(source), numbers(target)
        if left == right:
            continue
        if key in reviewed and reviewed[key]["sha256"] == signature(rows, english, index):
            continue
        kind = ("added" if not left else "missing" if not right else
                "changed" if len(left) == len(right) else "count")
        yield dict(id=key, kind=kind, source=left, english=right)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--pending", action="store_true",
                        help="omit reviewed quantities while their context is unchanged")
    args = parser.parse_args()
    rows = list(scan(args.pending))
    print(len(rows), "review candidates", dict(Counter(r["kind"] for r in rows)))
    if args.write:
        path = WORK / "source" / ("number-pending.json" if args.pending else "number-review.json")
        path.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf8")
        print(path)
