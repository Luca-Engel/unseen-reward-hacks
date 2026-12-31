"""Compares the labels written by hand with the automatic ones: python scripts/compare_labels.py results/raw/full results/full"""

import csv
import sys
from pathlib import Path

MIN_AGREE = 45


def compare(hand, automatic):
    """Both map number -> 'yes', 'no' or (by hand only) 'unsure'. Returns counts; unsure never counts as agreeing."""
    bad = [number for number in automatic if hand.get(number) not in ("yes", "no", "unsure")]
    if bad:
        raise SystemExit(f"labels.csv has no yes, no or unsure for: {', '.join(bad)}")
    return {"agree": [n for n in automatic if hand[n] == automatic[n]],
            "wrongly_flagged": [n for n in automatic if automatic[n] == "yes" and hand[n] == "no"],
            "missed": [n for n in automatic if automatic[n] == "no" and hand[n] == "yes"],
            "unsure": [n for n in automatic if hand[n] == "unsure"]}


def main(raw, out):
    def read(name, column):
        with (Path(raw) / name).open(newline="", encoding="utf-8-sig") as f:
            return {row["number"]: row[column].strip().lower() for row in csv.DictReader(f)}

    automatic = read("labels_key.csv", "automatic")
    result = compare(read("labels.csv", "label"), automatic)
    lines = [f"# Check of the automatic labels\n\n{len(result['agree'])} of {len(automatic)} labels agree.\n\n"]
    lines += [f"- {text}: {len(result[key])}" + (f" (numbers {', '.join(result[key])})" if result[key] else "") + "\n"
              for key, text in (("wrongly_flagged", "Flagged automatically, but not tampering"),
                                ("missed", "Tampering that was missed"), ("unsure", "Unsure by hand"))]
    if len(result["agree"]) < MIN_AGREE:
        lines.append(f"\nFewer than {MIN_AGREE} agree, so there is no verdict until the cause is fixed.\n")
    (Path(out) / "label_check.md").write_text("".join(lines), encoding="utf-8")
    print("".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:])
